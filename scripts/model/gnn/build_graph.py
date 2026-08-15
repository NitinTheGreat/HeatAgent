"""Build the spatial k-nearest-neighbour graph over the modelled points.

Nodes are the 10,489 modelled readings; node features are the same 24 tabular
features the Phase 3 baseline used. Edges join each node to its k nearest
neighbours in UTM 18N, subject to a maximum distance so that an isolated point
does not get linked to something half a kilometre away just to fill its quota.

**The target is never a node feature, and never travels along an edge.** Message
passing moves feature vectors only. If the UHI Index were in the node features, a
test node would read its training neighbours' answers directly and the whole
evaluation would be meaningless.

That is the obvious leak. The subtle one is this: even with features alone, a
test node aggregates from training nodes that are metres away, which is exactly
the adjacency spatial cross-validation exists to break. Blocking the *folds*
does not automatically block the *graph*. So this module measures, for every
spatial fold, what fraction of edges cross the train/test boundary, and
`train_gnn.py` reports the model both with those edges intact and with them
severed. The gap between the two is the honest read on how much the graph is
quietly undoing the spatial split.

Usage
-----
    python -m scripts.model.gnn.build_graph
"""

from __future__ import annotations

import json

import numpy as np
import pyproj
from scipy.spatial import cKDTree

from .. import config as cfg
from .. import spatial_cv
from ..prepare_data import load_model_data


def build_knn_edges(x: np.ndarray, y: np.ndarray, k: int, max_distance: float):
    """Symmetric kNN edge list with a distance cutoff.

    Returns (edge_index [2, E], edge_distance [E]). Edges are stored in both
    directions so message passing is undirected.
    """
    coords = np.column_stack([x, y])
    tree = cKDTree(coords)
    # k + 1 because the first neighbour of any point is itself.
    distances, neighbours = tree.query(coords, k=k + 1)

    sources, targets, lengths = [], [], []
    for i in range(len(coords)):
        for d, j in zip(distances[i][1:], neighbours[i][1:]):
            if not np.isfinite(d) or d > max_distance:
                continue
            sources.append(i)
            targets.append(int(j))
            lengths.append(float(d))

    # Deduplicate into an undirected set, then emit both directions.
    seen = set()
    undirected = []
    for s, t, d in zip(sources, targets, lengths):
        key = (min(s, t), max(s, t))
        if key in seen:
            continue
        seen.add(key)
        undirected.append((key[0], key[1], d))

    edge_index = np.empty((2, len(undirected) * 2), dtype=np.int64)
    edge_distance = np.empty(len(undirected) * 2, dtype=np.float32)
    for n, (s, t, d) in enumerate(undirected):
        edge_index[0, 2 * n] = s
        edge_index[1, 2 * n] = t
        edge_index[0, 2 * n + 1] = t
        edge_index[1, 2 * n + 1] = s
        edge_distance[2 * n] = d
        edge_distance[2 * n + 1] = d

    return edge_index, edge_distance


def cross_boundary_fraction(edge_index: np.ndarray, train_idx, test_idx) -> dict:
    """How many edges straddle the train/test split of one fold."""
    membership = np.full(edge_index.max() + 1, -1, dtype=np.int8)
    membership[np.asarray(train_idx)] = 0
    membership[np.asarray(test_idx)] = 1

    a = membership[edge_index[0]]
    b = membership[edge_index[1]]
    crossing = (a != b) & (a >= 0) & (b >= 0)
    # Edges a test node would actually read from during aggregation.
    into_test = crossing & (b == 1)

    test_nodes = np.asarray(test_idx)
    incident = np.isin(edge_index[1], test_nodes)
    test_edges = int(incident.sum())

    return {
        "edges_total": int(edge_index.shape[1]),
        "edges_crossing": int(crossing.sum()),
        "crossing_fraction": float(crossing.sum() / edge_index.shape[1]),
        "edges_into_test_nodes": int(test_edges),
        "of_those_from_training": int(into_test.sum()),
        "test_node_inbound_from_training_fraction":
            float(into_test.sum() / test_edges) if test_edges else 0.0,
    }


def main() -> int:
    frame, features, prep = load_model_data(verbose=False)
    print(f"Graph over {len(frame):,} nodes, {len(features)} node features")

    transformer = pyproj.Transformer.from_crs(cfg.WGS84, cfg.METRIC_CRS, always_xy=True)
    x, y = transformer.transform(frame["Longitude"].to_numpy(), frame["Latitude"].to_numpy())

    edge_index, edge_distance = build_knn_edges(
        x, y, cfg.GNN_K_NEIGHBOURS, cfg.GNN_MAX_EDGE_DISTANCE_M)

    degrees = np.bincount(edge_index[0], minlength=len(frame))
    print(f"  k={cfg.GNN_K_NEIGHBOURS}, max edge {cfg.GNN_MAX_EDGE_DISTANCE_M:.0f} m")
    print(f"  {edge_index.shape[1]:,} directed edges "
          f"({edge_index.shape[1] // 2:,} undirected)")
    print(f"  degree: median {np.median(degrees):.0f}, min {degrees.min()}, "
          f"max {degrees.max()}, isolated nodes {(degrees == 0).sum()}")
    print(f"  edge length: median {np.median(edge_distance):.1f} m, "
          f"max {edge_distance.max():.1f} m")

    # ---- the leakage audit -------------------------------------------------
    blocks = spatial_cv.assign_blocks(frame["Latitude"].to_numpy(),
                                      frame["Longitude"].to_numpy())
    folds = spatial_cv.spatial_folds(blocks, cfg.N_FOLDS)

    audits = [cross_boundary_fraction(edge_index, tr, te) for tr, te in folds]
    mean_crossing = float(np.mean([a["crossing_fraction"] for a in audits]))
    mean_inbound = float(np.mean(
        [a["test_node_inbound_from_training_fraction"] for a in audits]))

    print(f"\nCross-boundary edge audit (spatial folds):")
    for i, audit in enumerate(audits):
        print(f"  fold {i + 1}: {audit['crossing_fraction'] * 100:5.2f}% of edges cross "
              f"the split; {audit['test_node_inbound_from_training_fraction'] * 100:5.2f}% "
              f"of edges into test nodes come from training nodes")
    print(f"  mean: {mean_crossing * 100:.2f}% crossing, "
          f"{mean_inbound * 100:.2f}% of test-node inbound edges from training")

    train_idx, holdout_idx = spatial_cv.spatial_holdout(blocks)
    holdout_audit = cross_boundary_fraction(edge_index, train_idx, holdout_idx)
    print(f"  held-out neighbourhoods: "
          f"{holdout_audit['crossing_fraction'] * 100:.2f}% crossing, "
          f"{holdout_audit['test_node_inbound_from_training_fraction'] * 100:.2f}% "
          f"inbound from training")

    cfg.GRAPH_PATH.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        cfg.GRAPH_PATH,
        edge_index=edge_index,
        edge_distance=edge_distance,
        node_features=frame[features].to_numpy(dtype="float32"),
        target=frame[cfg.TARGET].to_numpy(dtype="float32"),
        latitude=frame["Latitude"].to_numpy(dtype="float64"),
        longitude=frame["Longitude"].to_numpy(dtype="float64"),
        blocks=blocks,
    )

    audit_payload = {
        "k": cfg.GNN_K_NEIGHBOURS,
        "max_edge_distance_m": cfg.GNN_MAX_EDGE_DISTANCE_M,
        "nodes": int(len(frame)),
        "directed_edges": int(edge_index.shape[1]),
        "median_edge_length_m": float(np.median(edge_distance)),
        "isolated_nodes": int((degrees == 0).sum()),
        "per_fold": audits,
        "mean_crossing_fraction": mean_crossing,
        "mean_test_inbound_from_training_fraction": mean_inbound,
        "holdout": holdout_audit,
        "feature_names": features,
        "note": (
            "The target is not a node feature and never travels along an edge. "
            "Cross-boundary edges still let a test node aggregate features from "
            "training nodes metres away, which is the adjacency spatial CV exists "
            "to break — train_gnn.py reports scores with these edges intact and "
            "with them severed."
        ),
    }
    (cfg.DOCS_DIR / "graph_audit.json").write_text(
        json.dumps(audit_payload, indent=2), encoding="utf-8")

    print(f"\nWrote {cfg.GRAPH_PATH.relative_to(cfg.REPO_ROOT).as_posix()} "
          f"and docs/graph_audit.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
