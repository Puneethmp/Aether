from __future__ import annotations

from pathlib import Path

from lantern.assemble import assemble_video as assemble_impl
from lantern.captions import generate_captions
from lantern.gate import gate_video as gate_impl
from lantern.metrics import metrics_for_video as metrics_impl
from lantern.voice import generate_voice


def new_video(type: str, slug: str) -> Path:
    root = Path("content") / "production"
    video_id = f"{type}_{slug}".replace(" ", "_")
    video_dir = root / video_id
    directories = [
        video_dir,
        video_dir / "voice",
        video_dir / "clips" / "raw",
        video_dir / "clips" / "approved",
        video_dir / "clips" / "rejected",
        video_dir / "captions",
        video_dir / "music",
        video_dir / "sfx",
        video_dir / "exports",
        video_dir / "publish",
        video_dir / "review",
    ]
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
    metadata_path = video_dir / "publish" / "metadata.md"
    if not metadata_path.exists():
        metadata_path.write_text("# Metadata\n\n")
    script_path = video_dir / "script.md"
    if not script_path.exists():
        script_path.write_text("# Script\n\n")
    return video_dir


def voice_for_video(video_dir: Path, dry_run: bool = False) -> tuple[Path, Path]:
    return generate_voice(video_dir, dry_run=dry_run)


def captions_for_video(video_dir: Path, dry_run: bool = False) -> tuple[Path, Path]:
    return generate_captions(video_dir, dry_run=dry_run)


def gate_video(video_dir: Path, dry_run: bool = False) -> Path:
    return gate_impl(video_dir, dry_run=dry_run)


def assemble_video(video_dir: Path, dry_run: bool = False) -> tuple[Path, Path]:
    return assemble_impl(video_dir, dry_run=dry_run)


def metrics_for_video(video_id: str, dry_run: bool = False) -> tuple[Path, Path]:
    return metrics_impl(video_id, dry_run=dry_run)
