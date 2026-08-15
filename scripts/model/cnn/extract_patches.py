"""Extract co-registered Sentinel-2 image patches, one per modelled point.

Eight channels per patch: the six surface-reflectance bands the Phase 2 pipeline
already cached (B02, B03, B04, B08, B11, B12, all on the common 10 m grid), plus
NDVI and NDBI as derived channels. Handing the CNN the indices as well as the raw
bands is deliberate — they are known to carry signal here, and making the network
rediscover a ratio from 8k training samples wastes capacity it does not have.

Patches are **not normalised here.** Per-channel mean and standard deviation have
to be computed on each training fold and applied to that fold's validation and
test rows; normalising the whole array once with global statistics would leak
test-fold information into training. `train_cnn.py` does the normalising.

Output is a single memory-mapped float16 array plus a JSON sidecar, so training
runs map it rather than re-extracting.

Usage
-----
    python -m scripts.model.cnn.extract_patches
    python -m scripts.model.cnn.extract_patches --force
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pyproj
import rioxarray  # noqa: F401  — registers the .rio accessor

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from features import config as fcfg  # noqa: E402

from .. import config as cfg  # noqa: E402


def _scene_id() -> str:
    decision = json.loads((fcfg.CACHE_DIR / "s2_scene_choice.json").read_text(encoding="utf-8"))
    return decision["chosen"]["id"]


def _load_stack(scene: str) -> tuple[np.ndarray, object, object]:
    """(channels, height, width) float32 stack on the shared 10 m grid."""
    layers, names = [], []
    reference = None

    for band in cfg.PATCH_BANDS:
        path = fcfg.CACHE_DIR / f"s2_{scene}_{band}.tif"
        if not path.exists():
            raise SystemExit(
                f"{path.name} not cached — run `python scripts/build_features.py` first.")
        da = rioxarray.open_rasterio(path, masked=True, chunks=None)
        if "band" in da.dims:
            da = da.isel(band=0, drop=True)
        if reference is None:   # `or` would coerce the DataArray to a bool
            reference = da
        layers.append(np.asarray(da.values, dtype="float32"))
        names.append(band)

    for derived in cfg.PATCH_DERIVED:
        path = fcfg.CACHE_DIR / f"s2_{scene}_{derived}.tif"
        da = rioxarray.open_rasterio(path, masked=True, chunks=None)
        if "band" in da.dims:
            da = da.isel(band=0, drop=True)
        layers.append(np.asarray(da.values, dtype="float32"))
        names.append(derived)

    shapes = {layer.shape for layer in layers}
    if len(shapes) != 1:
        raise SystemExit(f"channels have mismatched shapes: {shapes}")

    return np.stack(layers), reference, names


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="re-extract even if cached")
    args = parser.parse_args()

    if cfg.PATCH_ARRAY.exists() and not args.force:
        meta = json.loads(cfg.PATCH_META.read_text(encoding="utf-8"))
        print(f"{cfg.PATCH_ARRAY.relative_to(cfg.REPO_ROOT).as_posix()} already exists "
              f"({meta['n_points']:,} patches) — use --force to re-extract.")
        return 0

    started = time.time()
    points = pd.read_csv(cfg.MODEL_DATA_CSV)
    scene = _scene_id()
    print(f"Scene {scene}")
    print(f"Extracting {len(points):,} patches of "
          f"{cfg.PATCH_SIZE_PX}x{cfg.PATCH_SIZE_PX} px "
          f"({cfg.PATCH_SIZE_PX * 10} m footprint), {len(cfg.PATCH_BANDS)} bands + "
          f"{len(cfg.PATCH_DERIVED)} derived")

    stack, reference, channel_names = _load_stack(scene)
    n_channels, height, width = stack.shape
    print(f"  source grid {height} x {width} px, {n_channels} channels")

    # Replace masked pixels with the per-channel median: a NaN anywhere in a
    # patch would poison every convolution that touches it. The median keeps the
    # patch statistically neutral rather than punching a hole in it.
    nan_fraction = []
    for c in range(n_channels):
        channel = stack[c]
        bad = ~np.isfinite(channel)
        nan_fraction.append(float(bad.mean()))
        if bad.any():
            channel[bad] = float(np.nanmedian(channel))

    transform = reference.rio.transform()
    transformer = pyproj.Transformer.from_crs(cfg.WGS84, reference.rio.crs, always_xy=True)
    x, y = transformer.transform(points["Longitude"].to_numpy(), points["Latitude"].to_numpy())
    cols = np.floor((x - transform.c) / transform.a).astype(np.int64)
    rows = np.floor((y - transform.f) / transform.e).astype(np.int64)

    size = cfg.PATCH_SIZE_PX
    half = size // 2

    cfg.PATCHES_DIR.mkdir(parents=True, exist_ok=True)
    out = np.lib.format.open_memmap(
        cfg.PATCH_ARRAY, mode="w+", dtype=cfg.PATCH_DTYPE,
        shape=(len(points), n_channels, size, size))

    padded_flags = np.zeros(len(points), dtype=bool)

    for i in range(len(points)):
        r0, c0 = rows[i] - half, cols[i] - half
        r1, c1 = r0 + size, c0 + size

        # Clip to the scene, then pad the shortfall by repeating the edge pixel.
        sr0, sc0 = max(r0, 0), max(c0, 0)
        sr1, sc1 = min(r1, height), min(c1, width)

        if sr0 >= sr1 or sc0 >= sc1:
            # Entirely outside the scene: should not happen for validated points.
            out[i] = 0
            padded_flags[i] = True
            continue

        window = stack[:, sr0:sr1, sc0:sc1]
        pad_top, pad_left = sr0 - r0, sc0 - c0
        pad_bottom, pad_right = r1 - sr1, c1 - sc1
        if pad_top or pad_bottom or pad_left or pad_right:
            window = np.pad(
                window,
                ((0, 0), (pad_top, pad_bottom), (pad_left, pad_right)),
                mode="edge",
            )
            padded_flags[i] = True

        out[i] = window.astype(cfg.PATCH_DTYPE)

        if (i + 1) % 2000 == 0:
            print(f"    {i + 1:,}/{len(points):,}", end="\r")

    out.flush()
    print(f"    {len(points):,}/{len(points):,}          ")

    meta = {
        "scene": scene,
        "n_points": int(len(points)),
        "patch_size_px": size,
        "footprint_m": size * 10,
        "channels": channel_names,
        "dtype": cfg.PATCH_DTYPE,
        "padded_points": int(padded_flags.sum()),
        "padded_pct": float(padded_flags.mean() * 100),
        "source_nan_fraction_per_channel": dict(zip(channel_names, nan_fraction)),
        "array_mb": round(cfg.PATCH_ARRAY.stat().st_size / 1e6, 1),
        "note": (
            "Not normalised. Per-channel statistics must be computed on each "
            "training fold and applied to that fold's held-out rows."
        ),
    }
    cfg.PATCH_META.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    np.save(cfg.PATCHES_DIR / "padded_flags.npy", padded_flags)

    print(f"\nWrote {cfg.PATCH_ARRAY.relative_to(cfg.REPO_ROOT).as_posix()} "
          f"({meta['array_mb']} MB, {cfg.PATCH_DTYPE})")
    print(f"  {meta['padded_points']:,} patches ({meta['padded_pct']:.2f}%) "
          f"needed edge padding")
    worst = max(nan_fraction)
    print(f"  masked source pixels filled with the channel median "
          f"(worst channel {worst * 100:.2f}%)")
    print(f"Runtime {time.time() - started:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
