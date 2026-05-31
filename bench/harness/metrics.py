"""Result schemas shared across benchmarks. Plain dataclasses → JSON.

Every measured field is recorded so a run is fully reproducible and auditable.
Nothing here is GPU-specific; the benchmarks fill these in.
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class GpuStats:
    """Aggregated GPU telemetry over a single generation."""

    available: bool = False
    gpu_name: str = ""
    util_avg_pct: float = 0.0
    util_peak_pct: float = 0.0
    vram_avg_mb: float = 0.0
    vram_peak_mb: float = 0.0
    vram_total_mb: float = 0.0
    samples: int = 0


@dataclass
class VideoQuality:
    """Automated, deterministic quality proxies for a generated clip."""

    resolution_ok: bool = False
    width: int = 0
    height: int = 0
    duration_s: float = 0.0
    fps: float = 0.0
    black_frame: bool = False          # any near-black frame → failed render
    static_ratio: float = 0.0          # fraction of frozen frame-pairs (LTX I2V failure tell)
    temporal_variance: float = 0.0     # mean frame-to-frame change (motion present?)
    corrupt: bool = False              # green/gray/NaN-style corruption heuristic
    auto_pass: bool = False            # all automated gates passed


@dataclass
class AudioQuality:
    """Automated quality proxies for a generated narration."""

    duration_s: float = 0.0
    sample_rate: int = 0
    clipping_ratio: float = 0.0        # fraction of clipped samples
    silence_ratio: float = 0.0         # fraction below noise floor
    max_silence_gap_s: float = 0.0     # longest mid-audio dropout
    sec_per_char: float = 0.0          # pacing sanity
    auto_pass: bool = False


@dataclass
class HumanScore:
    """Filled in later by review/review_cli.py. None until reviewed."""

    score_1_5: float | None = None
    reviewer: str | None = None
    notes: str | None = None


@dataclass
class GenerationResult:
    """One video generation attempt (Wan2.2 or LTX)."""

    case_id: str
    component: str
    category: str
    prompt: str
    seed: int
    status: str = "pending"            # success | failure | error
    failure_reason: str = ""
    runtime_s: float = 0.0
    cost_usd: float = 0.0
    gpu_rate_usd_per_hr: float = 0.0
    output_path: str = ""
    gpu: GpuStats = field(default_factory=GpuStats)
    quality_auto: VideoQuality = field(default_factory=VideoQuality)
    quality_human: HumanScore = field(default_factory=HumanScore)
    attempt: int = 1
    ts: float = field(default_factory=time.time)


@dataclass
class AudioResult:
    """One narration generation (Kokoro / MeloTTS / ElevenLabs reference)."""

    case_id: str
    engine: str
    script_id: str
    char_count: int = 0
    word_count: int = 0
    status: str = "pending"
    failure_reason: str = ""
    runtime_s: float = 0.0
    audio_duration_s: float = 0.0
    rtf: float = 0.0                    # realtime factor = runtime / audio_duration
    cost_usd: float = 0.0
    peak_ram_mb: float = 0.0
    gpu: GpuStats = field(default_factory=GpuStats)
    output_path: str = ""
    quality_auto: AudioQuality = field(default_factory=AudioQuality)
    quality_human: HumanScore = field(default_factory=HumanScore)
    long_form: bool = False
    ts: float = field(default_factory=time.time)


@dataclass
class ReliabilitySample:
    """One job inside the ComfyUI reliability loop."""

    idx: int
    ts: float
    status: str
    runtime_s: float
    vram_after_mb: float
    rss_after_mb: float
    failure_reason: str = ""


def to_json(obj: Any) -> str:
    return json.dumps(_clean(obj), indent=2)


def _clean(obj: Any) -> Any:
    if hasattr(obj, "__dataclass_fields__"):
        return {k: _clean(v) for k, v in asdict(obj).items()}
    if isinstance(obj, dict):
        return {k: _clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    return obj


def write_result(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(to_json(obj))
