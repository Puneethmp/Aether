"""Cost computation. Single source of truth: wall-clock × GPU $/sec.

GPU rate comes from config (RunPod tiers). This is intentionally simple so the
cost number is auditable and matches the cost model spreadsheet's methodology.
"""

from __future__ import annotations


def gpu_cost_usd(runtime_s: float, rate_usd_per_hr: float) -> float:
    return round(runtime_s * (rate_usd_per_hr / 3600.0), 6)


def per_video_cost(
    clip_runtimes_s: list[float],
    rate_usd_per_hr: float,
    attempts_multiplier: float = 1.0,
    overhead_s: float = 0.0,
) -> float:
    """Cost of a finished video = (sum of accepted clips × attempts) + overhead."""
    total_s = sum(clip_runtimes_s) * attempts_multiplier + overhead_s
    return gpu_cost_usd(total_s, rate_usd_per_hr)
