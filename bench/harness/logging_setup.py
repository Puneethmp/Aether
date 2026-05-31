"""Structured logging to console + a per-run logfile under results/."""

from __future__ import annotations

import logging
import sys
from pathlib import Path


def setup_logging(results_root: Path, level: str = "INFO") -> None:
    results_root.mkdir(parents=True, exist_ok=True)
    fmt = "%(asctime)s %(levelname)s %(name)s %(message)s"
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]
    fh = logging.FileHandler(results_root / "bench.log")
    fh.setFormatter(logging.Formatter(fmt))
    handlers.append(fh)
    logging.basicConfig(level=getattr(logging, level.upper(), logging.INFO),
                        format=fmt, handlers=handlers, force=True)
