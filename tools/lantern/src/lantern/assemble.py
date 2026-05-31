from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

from lantern.config import get_settings
from lantern.logger import get_logger, log_event
from lantern.models import ShotList
from lantern.utils import load_yaml

if TYPE_CHECKING:
    from lantern.backends import MediaTool

logger = get_logger("assemble")

MASTER_LUFS = -14  # YouTube master
TIKTOK_LUFS = -16  # TikTok export


class AssembleError(RuntimeError):
    pass


def _load_shotlist(video_dir: Path) -> ShotList:
    shotlist_path = video_dir / "shotlist.yaml"
    if not shotlist_path.exists():
        raise AssembleError(f"Missing shotlist.yaml in {video_dir}")
    return ShotList.model_validate(load_yaml(shotlist_path))


def _choose_single_media(path: Path, extensions: list[str]) -> Path:
    candidates = [p for ext in extensions for p in path.glob(f"*.{ext}")]
    if len(candidates) == 1:
        return candidates[0]
    if not candidates:
        raise AssembleError(f"No media files found in {path}")
    raise AssembleError(f"Multiple media files found in {path}; expected exactly one.")


def _build_segments(video_dir: Path, shotlist: ShotList) -> list[tuple[Path, float | None]]:
    """Resolve each approved clip + the duration it occupies on the VO spine.

    A clip's window length comes from its own ``end_s`` if set, otherwise the gap
    to the next shot's ``start_s`` (items are non-decreasing). The final shot,
    with no successor and no ``end_s``, plays to its natural length (``None``).
    Trimming each clip to its window is how the shotlist timings are honored
    instead of bare-concatenating full clips.
    """
    approved_dir = video_dir / "clips" / "approved"
    items = shotlist.items
    segments: list[tuple[Path, float | None]] = []
    for index, item in enumerate(items):
        clip_path = approved_dir / f"{item.clip_id}.mp4"
        if not clip_path.exists():
            raise AssembleError(f"Approved clip missing: {clip_path}")
        if item.end_s is not None:
            duration: float | None = item.end_s - item.start_s
        elif index + 1 < len(items):
            duration = items[index + 1].start_s - item.start_s
        else:
            duration = None
        if duration is not None and duration <= 0:
            duration = None
        segments.append((clip_path, duration))
    return segments


def _slug(video_id: str) -> str:
    """Bare content slug for the export name (CLAUDE.md §27): the part after the
    ``<type>_`` prefix — ``S04_ganesha`` → ``ganesha``."""
    return video_id.split("_", 1)[1] if "_" in video_id else video_id


def _verify_export(media: MediaTool, path: Path) -> None:
    width, height = media.probe_resolution(path)
    if (width, height) != (1080, 1920):
        raise AssembleError(f"Export resolution is {width}x{height}; expected 1080x1920.")


def assemble_video(video_dir: Path, media: MediaTool) -> tuple[Path, Path]:
    """Assemble the final edit: trim approved clips to the shotlist, splice the
    branding asset, mix ducked music under the VO, burn captions, and master to
    −14 LUFS (YouTube) and −16 LUFS (TikTok)."""
    log_event(logger, "assemble.start", asset_id=video_dir.name)
    shotlist = _load_shotlist(video_dir)
    segments = _build_segments(video_dir, shotlist)
    export_dir = video_dir / "exports"
    export_dir.mkdir(parents=True, exist_ok=True)

    timeline = export_dir / "timeline.mp4"
    media.trim_concat(segments, timeline)

    settings = get_settings()
    visual_path = timeline
    if video_dir.name.startswith("LF"):
        if not settings.sting_long_form_path:
            raise AssembleError("STING_LONG_FORM_PATH is not configured.")
        visual_path = export_dir / "timeline_with_sting.mp4"
        media.prepend_or_append(settings.sting_long_form_path, timeline, visual_path, prepend=True)
    else:
        if not settings.name_card_short_path:
            raise AssembleError("NAME_CARD_SHORT_PATH is not configured.")
        visual_path = export_dir / "timeline_with_namecard.mp4"
        media.prepend_or_append(settings.name_card_short_path, timeline, visual_path, prepend=False)

    voice_path = next((video_dir / "voice").glob(f"{video_dir.name}_vo_norm.wav"), None)
    if voice_path is None:
        raise AssembleError("Normalized voice file not found.")
    music_path = _choose_single_media(video_dir / "music", ["wav", "mp3", "m4a", "aac"])
    captions_path = next((video_dir / "captions").glob("*.ass"), None)
    if captions_path is None:
        raise AssembleError("Caption file not found in captions/.")

    basename = f"mythology_{datetime.now():%Y%m%d}_{_slug(video_dir.name)}_v1"
    final_path = export_dir / f"{basename}.mp4"
    tiktok_path = export_dir / f"{basename}_tiktok.mp4"
    for out_path, target_i in ((final_path, MASTER_LUFS), (tiktok_path, TIKTOK_LUFS)):
        media.render_final(
            visual=visual_path,
            voice=voice_path,
            music=music_path,
            captions=captions_path,
            out_path=out_path,
            target_i=target_i,
        )
        _verify_export(media, out_path)

    log_event(
        logger,
        "assemble.done",
        asset_id=video_dir.name,
        shots=len(segments),
        master=final_path.name,
        tiktok=tiktok_path.name,
    )
    return final_path, tiktok_path
