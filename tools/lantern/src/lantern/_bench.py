"""Bridge onto the benchmark harness so lantern reuses its quality proxies and
mock artifact writers instead of duplicating them.

``bench/harness`` modules import each other as top-level ``harness.*``, so the
``bench/`` directory must be on ``sys.path`` and imports must resolve as
``harness.<mod>`` — importing as ``bench.harness.<mod>`` can never work because
the package's own internal imports (``from harness.metrics import ...``) would
fail to resolve. Import this module for its side effect before importing any
``harness.*`` symbol.
"""

from __future__ import annotations

import sys
from pathlib import Path

# tools/lantern/src/lantern/_bench.py → parents[4] == repo root.
BENCH_DIR = Path(__file__).resolve().parents[4] / "bench"
if str(BENCH_DIR) not in sys.path:
    sys.path.insert(0, str(BENCH_DIR))
