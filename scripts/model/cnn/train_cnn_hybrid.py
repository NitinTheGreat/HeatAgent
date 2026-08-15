"""Hybrid CNN — image patch embedding concatenated with the 24 tabular features.

This is a thin entry point. The hybrid shares every line of its training and
evaluation code with the image-only CNN in `train_cnn.py`, and that is the point:
two separately maintained training loops would drift, and the comparison between
the variants — which is the reason both exist — would stop meaning anything. The
architectures differ by one concatenation, so they live together and this module
just fixes the variant flag.

Usage
-----
    python -m scripts.model.cnn.train_cnn_hybrid --smoke-test
    python -m scripts.model.cnn.train_cnn_hybrid

Equivalent to `python -m scripts.model.cnn.train_cnn --variant hybrid`.
"""

from __future__ import annotations

import sys

from .train_cnn import main

if __name__ == "__main__":
    if "--variant" not in sys.argv:
        sys.argv += ["--variant", "hybrid"]
    raise SystemExit(main())
