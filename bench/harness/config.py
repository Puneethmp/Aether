"""Configuration loading + models. YAML in, validated objects out.

No secrets here. GPU rates, ComfyUI URL, paths, seeds, and thresholds all live
in config/ so a run is reproducible and a re-run on different hardware only
changes the YAML, never the code.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class GpuRates:
    """USD/hour per RunPod tier (from the validation report; re-verify)."""

    rates_usd_per_hr: dict[str, float] = field(default_factory=dict)

    def rate(self, tier: str) -> float:
        if tier not in self.rates_usd_per_hr:
            raise KeyError(f"Unknown GPU tier '{tier}'. Known: {list(self.rates_usd_per_hr)}")
        return float(self.rates_usd_per_hr[tier])


@dataclass
class BenchConfig:
    comfyui_url: str
    gpu_tier: str
    seed: int
    results_dir: Path
    artifacts_dir: Path
    poll_timeout_s: int
    poll_interval_s: float
    gpu_rates: GpuRates
    comfyui_restart_cmd: str
    raw: dict[str, Any]

    @property
    def gpu_rate_usd_per_hr(self) -> float:
        return self.gpu_rates.rate(self.gpu_tier)

    def config_hash(self) -> str:
        return hashlib.sha256(
            yaml.safe_dump(self.raw, sort_keys=True).encode()
        ).hexdigest()[:12]


def load_config(path: str | Path) -> BenchConfig:
    raw = yaml.safe_load(Path(path).read_text())
    root = Path(raw.get("results_root", "results"))
    return BenchConfig(
        comfyui_url=raw["comfyui"]["url"].rstrip("/"),
        gpu_tier=raw["gpu"]["tier"],
        seed=int(raw.get("seed", 42)),
        results_dir=root / "metrics",
        artifacts_dir=root / "artifacts",
        poll_timeout_s=int(raw["comfyui"].get("poll_timeout_s", 600)),
        poll_interval_s=float(raw["comfyui"].get("poll_interval_s", 1.0)),
        gpu_rates=GpuRates(raw["gpu"]["rates_usd_per_hr"]),
        comfyui_restart_cmd=raw["comfyui"].get("restart_cmd", ""),
        raw=raw,
    )


def load_yaml(path: str | Path) -> dict[str, Any]:
    return yaml.safe_load(Path(path).read_text())
