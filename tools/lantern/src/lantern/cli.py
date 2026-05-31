# NOTE: deliberately no `from __future__ import annotations` here — Typer reads
# option/argument types from the runtime annotations; keeping them concrete (not
# stringized) is the robust way to bind flags like --dry-run as real bools.
from pathlib import Path

import typer

from lantern.commands import (
    assemble_video,
    captions_for_video,
    gate_video,
    metrics_for_video,
    new_video,
    voice_for_video,
)

app = typer.Typer()


@app.command()
def new(type: str, slug: str) -> None:
    """Scaffold a new video workspace under content/production."""
    new_video(type=type, slug=slug)


@app.command()
def voice(
    video_dir: Path,
    dry_run: bool = typer.Option(False, "--dry-run", help="Run without external API calls."),
) -> None:
    """Generate narration audio for a script."""
    voice_for_video(video_dir=video_dir, dry_run=dry_run)


@app.command()
def captions(
    video_dir: Path, dry_run: bool = typer.Option(False, "--dry-run", help="Run without WhisperX.")
) -> None:
    """Generate captions from normalized voice audio."""
    captions_for_video(video_dir=video_dir, dry_run=dry_run)


@app.command()
def gate(
    video_dir: Path,
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Perform a dry run without moving files."
    ),
) -> None:
    """Run the automated clip quality gate."""
    gate_video(video_dir=video_dir, dry_run=dry_run)


@app.command()
def assemble(
    video_dir: Path,
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Build the timeline without calling ffmpeg."
    ),
) -> None:
    """Assemble the final edit from approved clips."""
    assemble_video(video_dir=video_dir, dry_run=dry_run)


@app.command()
def metrics(
    video_id: str,
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Parse sample metrics without calling YouTube."
    ),
) -> None:
    """Fetch and persist YouTube analytics for a published video."""
    metrics_for_video(video_id=video_id, dry_run=dry_run)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
