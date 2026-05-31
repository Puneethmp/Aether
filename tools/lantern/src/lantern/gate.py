from __future__ import annotations

import sys
from json import dump
from pathlib import Path

# Reuse the benchmark harness's quality proxies. bench/harness modules import each
# other as top-level `harness.*`, so put bench/ on sys.path and import from there
# (importing as `bench.harness.quality` breaks on its internal `harness.*` imports).
_BENCH_DIR = Path(__file__).resolve().parents[4] / "bench"
if str(_BENCH_DIR) not in sys.path:
    sys.path.insert(0, str(_BENCH_DIR))

from harness.quality import analyze_video  # noqa: E402


def clip_passes(quality: object) -> bool:
    return (
        quality.resolution_ok
        and not quality.black_frame
        and not quality.corrupt
        and quality.static_ratio < 0.5
        and quality.temporal_variance >= 1.5
    )


def gate_video(video_dir: Path, dry_run: bool = False) -> Path:
    raw_dir = video_dir / "clips" / "raw"
    approved_dir = video_dir / "clips" / "approved"
    rejected_dir = video_dir / "clips" / "rejected"
    if not raw_dir.exists():
        raise FileNotFoundError(f"Raw clips directory not found: {raw_dir}")
    approved_dir.mkdir(parents=True, exist_ok=True)
    rejected_dir.mkdir(parents=True, exist_ok=True)
    report: dict[str, dict[str, object]] = {}
    for clip_path in sorted(raw_dir.glob("*.mp4")):
        quality = analyze_video(clip_path)
        verdict = clip_passes(quality)
        report[clip_path.name] = {
            "resolution_ok": quality.resolution_ok,
            "black_frame": quality.black_frame,
            "static_ratio": quality.static_ratio,
            "temporal_variance": quality.temporal_variance,
            "corrupt": quality.corrupt,
            "verdict": "approved" if verdict else "rejected",
        }
        if not dry_run:
            target = approved_dir if verdict else rejected_dir
            target_path = target / clip_path.name
            clip_path.rename(target_path)
    report_path = video_dir / "gate_report.json"
    with report_path.open("w", encoding="utf-8") as handle:
        dump(report, handle, indent=2)
    return report_path
