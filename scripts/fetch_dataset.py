"""Acquire and validate the 2025 EY Open Science AI & Data Challenge UHI training data.

Target dataset: ground-traverse Urban Heat Island Index measurements for ~11,229
points across the Bronx and Manhattan (New York City), collected 24 July 2021.

Source strategy
---------------
(a) The official EY challenge data-description page sits behind a participant
    login, so it cannot be fetched programmatically. It is still attempted first
    (and recorded as unreachable) so the provenance trail is honest.
(b) Fall back to public GitHub mirrors, preferring one that publishes the
    officially corrected file name ``Training_data_uhi_index_2025-02-18.csv``
    over earlier, superseded releases.

Every candidate is validated before it is accepted; the first candidate that
passes all checks is written to ``data/raw/uhi_training.csv``.

Usage
-----
    python scripts/fetch_dataset.py            # fetch if missing
    python scripts/fetch_dataset.py --force    # re-fetch and overwrite
"""

from __future__ import annotations

import argparse
import hashlib
import io
import sys
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = REPO_ROOT / "data" / "raw"
OUT_CSV = RAW_DIR / "uhi_training.csv"

EXPECTED_ROWS = 11_229
ROW_TOLERANCE = 0.01  # flag if row count differs by more than 1%

# NYC (Bronx + Manhattan) sanity envelope, deliberately generous.
NYC_BBOX = {"lat_min": 40.60, "lat_max": 41.00, "lon_min": -74.20, "lon_max": -73.70}

OFFICIAL_PAGE = (
    "https://challenge.ey.com/challenges/"
    "the-2025-ey-open-science-ai-and-data-challenge-cooling-urban-heat-islands-"
    "external-participants/data-description"
)

# Ordered candidates. `note` explains why each sits where it does.
CANDIDATES = [
    {
        "name": "ErDipeshPaudel/EY-Open-Science-AI-Data-Challenge",
        "url": (
            "https://raw.githubusercontent.com/ErDipeshPaudel/"
            "EY-Open-Science-AI-Data-Challenge/main/"
            "Training_data_uhi_index_2025-02-18.csv"
        ),
        "note": "Publishes the officially corrected 2025-02-18 file name verbatim.",
    },
    {
        "name": "DhanuRedd/EY-AI-challenge-2025",
        "url": (
            "https://raw.githubusercontent.com/DhanuRedd/"
            "EY-AI-challenge-2025/main/Training_data.csv"
        ),
        "note": "Same byte size as the 2025-02-18 file but generically named.",
    },
    {
        "name": "pranamg/2025_EY_Open_Science_AI_Data_Challenge",
        "url": (
            "https://raw.githubusercontent.com/pranamg/"
            "2025_EY_Open_Science_AI_Data_Challenge/main/data/raw/"
            "Training_data_uhi_index.csv"
        ),
        "note": "Smaller file (586 KB vs 598 KB) — likely the superseded release.",
    },
]

# Column-name synonyms, matched case-insensitively after stripping non-alphanumerics.
COLUMN_ROLES = {
    "latitude": ("latitude", "lat"),
    "longitude": ("longitude", "lon", "long", "lng"),
    "uhi_index": ("uhiindex", "uhi", "uhiindexvalue", "target"),
    "datetime": ("datetime", "timestamp", "time", "datetimelocal", "date"),
}


def _norm(name: str) -> str:
    return "".join(ch for ch in name.lower() if ch.isalnum())


def resolve_columns(columns) -> dict[str, str | None]:
    """Map each logical role to the actual column name present, or None."""
    lookup = {_norm(c): c for c in columns}
    resolved: dict[str, str | None] = {}
    for role, synonyms in COLUMN_ROLES.items():
        resolved[role] = next((lookup[s] for s in synonyms if s in lookup), None)
    return resolved


def download(url: str, timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "HeatAgent/0.1 (phase-1 setup)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def probe_official_page() -> str:
    """Attempt (a). Returns a human-readable outcome string; never raises."""
    try:
        body = download(OFFICIAL_PAGE, timeout=30)
    except (urllib.error.URLError, OSError) as exc:  # includes HTTPError
        return f"UNREACHABLE ({type(exc).__name__}: {exc})"
    text = body.decode("utf-8", errors="replace").lower()
    if any(k in text for k in ("sign in", "login", "log in", "register")):
        return "REACHED but gated behind participant login — no direct CSV link exposed"
    return "REACHED but no downloadable training CSV link found in page HTML"


def validate(raw: bytes, source_name: str) -> tuple[bool, pd.DataFrame | None, list[str]]:
    """Run every acceptance check. Returns (passed, dataframe, report_lines)."""
    lines: list[str] = []
    ok = True

    def check(label: str, passed: bool, detail: str) -> None:
        nonlocal ok
        lines.append(f"  [{'PASS' if passed else 'FAIL'}] {label}: {detail}")
        if not passed:
            ok = False

    # 1. Parses cleanly, no corrupted rows.
    try:
        df = pd.read_csv(io.BytesIO(raw))
    except Exception as exc:
        check("parses as CSV", False, f"{type(exc).__name__}: {exc}")
        return False, None, lines
    check("parses as CSV", True, f"{len(df):,} rows x {len(df.columns)} columns, no parse errors")

    # 2. Required columns present.
    cols = resolve_columns(df.columns)
    for role in ("latitude", "longitude", "uhi_index", "datetime"):
        check(
            f"has {role} column",
            cols[role] is not None,
            f"resolved to {cols[role]!r}" if cols[role] else "NOT FOUND",
        )
    if not ok:
        return False, df, lines

    # 3. Row count close to the documented 11,229.
    delta = abs(len(df) - EXPECTED_ROWS)
    check(
        "row count ~= 11,229",
        delta <= EXPECTED_ROWS * ROW_TOLERANCE,
        f"{len(df):,} rows (expected {EXPECTED_ROWS:,}, difference {delta:,})",
    )

    # 4. Coordinates and target are numeric and land inside NYC.
    lat = pd.to_numeric(df[cols["latitude"]], errors="coerce")
    lon = pd.to_numeric(df[cols["longitude"]], errors="coerce")
    uhi = pd.to_numeric(df[cols["uhi_index"]], errors="coerce")
    check(
        "coordinates/target fully numeric",
        not (lat.isna().any() or lon.isna().any() or uhi.isna().any()),
        f"non-numeric cells — lat:{int(lat.isna().sum())} lon:{int(lon.isna().sum())} uhi:{int(uhi.isna().sum())}",
    )
    check(
        "bounding box within NYC Bronx/Manhattan",
        (
            NYC_BBOX["lat_min"] <= lat.min()
            and lat.max() <= NYC_BBOX["lat_max"]
            and NYC_BBOX["lon_min"] <= lon.min()
            and lon.max() <= NYC_BBOX["lon_max"]
        ),
        f"lat [{lat.min():.5f}, {lat.max():.5f}], lon [{lon.min():.5f}, {lon.max():.5f}]",
    )

    # 5. Timestamps parse.
    ts = pd.to_datetime(df[cols["datetime"]], dayfirst=True, errors="coerce")
    check(
        "datetime column parses",
        not ts.isna().any(),
        f"{ts.min()} to {ts.max()}" if not ts.isna().all() else "all values unparseable",
    )

    lines.append(f"  [INFO] source: {source_name}")
    lines.append(f"  [INFO] sha256: {hashlib.sha256(raw).hexdigest()}")
    return ok, df, lines


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="re-download even if the file exists")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    if OUT_CSV.exists() and not args.force:
        print(f"{OUT_CSV.relative_to(REPO_ROOT)} already exists — use --force to re-fetch.")
        return 0

    print("(a) Official EY data-description page")
    print(f"    {OFFICIAL_PAGE}")
    print(f"    -> {probe_official_page()}\n")

    print("(b) Public GitHub mirrors\n")
    for cand in CANDIDATES:
        print(f"Trying {cand['name']}")
        print(f"  {cand['note']}")
        try:
            raw = download(cand["url"])
        except (urllib.error.URLError, OSError) as exc:
            print(f"  [FAIL] download: {type(exc).__name__}: {exc}\n")
            continue

        passed, _df, report = validate(raw, cand["url"])
        print("\n".join(report))
        if not passed:
            print("  -> rejected\n")
            continue

        OUT_CSV.write_bytes(raw)
        print(f"  -> ACCEPTED, saved to {OUT_CSV.relative_to(REPO_ROOT)}")
        print(f"\nFetched {date.today().isoformat()}. Record provenance in data/raw/DATA_SOURCES.md.")
        return 0

    print("No candidate source passed validation.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
