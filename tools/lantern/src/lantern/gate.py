from __future__ import annotations

from json import dump
from pathlib import Path
from typing import TYPE_CHECKING

from lantern import _bench  # noqa: F401  side effect: puts bench/ on sys.path
from lantern.logger import get_logger, log_event

from harness.quality import analyze_video  # noqa: E402  (needs bench on path)

if TYPE_CHECKING:
    from harness.metrics import VideoQuality

logger = get_logger("gate")


def clip_passes(quality: VideoQuality) -> bool:
    """The clip's verdict IS the bench harness's automated gate.

    Reusing ``auto_pass`` keeps lantern's gate identical to the runbook's
    reference (`bench/harness/quality.py`) — including the ``duration_s > 0.3``
    guard the old hand-rolled copy dropped — instead of re-deriving it.
    """
    return bool(quality.auto_pass)


def gate_video(video_dir: Path, dry_run: bool = False) -> Path:
    raw_dir = video_dir / "clips" / "raw"
    approved_dir = video_dir / "clips" / "approved"
    rejected_dir = video_dir / "clips" / "rejected"
    if not raw_dir.exists():
        raise FileNotFoundError(f"Raw clips directory not found: {raw_dir}")
    approved_dir.mkdir(parents=True, exist_ok=True)
    rejected_dir.mkdir(parents=True, exist_ok=True)

    report: dict[str, dict[str, object]] = {}
    approved = rejected = 0
    for clip_path in sorted(raw_dir.glob("*.mp4")):
        quality = analyze_video(clip_path)
        verdict = clip_passes(quality)
        approved += int(verdict)
        rejected += int(not verdict)
        report[clip_path.name] = {
            "resolution_ok": quality.resolution_ok,
            "black_frame": quality.black_frame,
            "static_ratio": quality.static_ratio,
            "temporal_variance": quality.temporal_variance,
            "duration_s": quality.duration_s,
            "corrupt": quality.corrupt,
            "verdict": "approved" if verdict else "rejected",
        }
        if not verdict:
            log_event(
                logger,
                "gate.reject",
                asset_id=video_dir.name,
                clip=clip_path.name,
                static_ratio=quality.static_ratio,
                black_frame=quality.black_frame,
                corrupt=quality.corrupt,
            )
        if not dry_run:
            target = approved_dir if verdict else rejected_dir
            clip_path.rename(target / clip_path.name)

    report_path = video_dir / "gate_report.json"
    with report_path.open("w", encoding="utf-8") as handle:
        dump(report, handle, indent=2)
    log_event(
        logger,
        "gate.done",
        asset_id=video_dir.name,
        approved=approved,
        rejected=rejected,
        dry_run=dry_run,
    )
    return report_path
