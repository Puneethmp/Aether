"""Tiny real fixtures for ``--dry-run`` so each command runs end to end with no
keys/GPU/ffmpeg while its genuine logic (gate classification, trim/placement,
acceptance, ffprobe check) still executes. Artifacts are written by reusing
``bench/harness/mock.py`` — real .mp4/.wav, not placeholders.
"""

from __future__ import annotations

import os
from pathlib import Path

from lantern import _bench  # noqa: F401  side effect: puts bench/ on sys.path
from lantern.captions import group_words, render_ass
from lantern.config import get_settings
from lantern.models import WordTiming

from harness.mock import _write_mp4, _write_sine_wav  # noqa: E402  (needs bench on path)

W, H, FPS = 1080, 1920, 24
_MUSIC_EXTS = ("wav", "mp3", "m4a", "aac")


def _has_any(directory: Path, extensions: tuple[str, ...]) -> bool:
    if not directory.exists():
        return False
    return any(path for ext in extensions for path in directory.glob(f"*.{ext}"))


def seed_gate_fixtures(video_dir: Path) -> None:
    """One clean clip (approved) + one frozen clip (rejected) so the gate's
    reject path actually runs."""
    raw = video_dir / "clips" / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    if _has_any(raw, ("mp4",)):
        return
    _write_mp4(raw / "shot1.mp4", W, H, FPS, 2.0, static=False)
    _write_mp4(raw / "shot2_frozen.mp4", W, H, FPS, 2.0, static=True)


def seed_voice_norm(video_dir: Path) -> None:
    voice = video_dir / "voice"
    voice.mkdir(parents=True, exist_ok=True)
    target = voice / f"{video_dir.name}_vo_norm.wav"
    if not target.exists():
        _write_sine_wav(target, 44100, 3.0)


def seed_captions_inputs(video_dir: Path) -> None:
    seed_voice_norm(video_dir)
    script = video_dir / "script.md"
    if not script.exists():
        script.write_text("Come closer. The lamp is lit.\n", encoding="utf-8")


def _seed_captions(video_dir: Path) -> None:
    captions = video_dir / "captions"
    captions.mkdir(parents=True, exist_ok=True)
    if _has_any(captions, ("ass",)):
        return
    words = [WordTiming(word="lantern", start=0.0, end=0.4)]
    (captions / f"{video_dir.name}.ass").write_text(
        render_ass(group_words(words)), encoding="utf-8"
    )


def _seed_branding(video_dir: Path) -> None:
    assets = video_dir / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    name_card = assets / "name_card.mp4"
    sting = assets / "sting.mp4"
    if not name_card.exists():
        _write_mp4(name_card, W, H, FPS, 1.0, static=False)
    if not sting.exists():
        _write_mp4(sting, W, H, FPS, 1.0, static=False)
    os.environ.setdefault("NAME_CARD_SHORT_PATH", str(name_card))
    os.environ.setdefault("STING_LONG_FORM_PATH", str(sting))
    get_settings.cache_clear()


def seed_assemble_fixtures(video_dir: Path) -> None:
    approved = video_dir / "clips" / "approved"
    approved.mkdir(parents=True, exist_ok=True)
    clip_ids = sorted(p.stem for p in approved.glob("*.mp4"))
    if not clip_ids:
        _write_mp4(approved / "shot1.mp4", W, H, FPS, 2.0, static=False)
        clip_ids = ["shot1"]

    shotlist = video_dir / "shotlist.yaml"
    if not shotlist.exists():
        rows: list[str] = []
        start = 0.0
        for clip_id in clip_ids:
            rows.append(
                f"- clip_id: {clip_id}\n  start_s: {start:.1f}\n  end_s: {start + 2.0:.1f}\n"
            )
            start += 2.0
        shotlist.write_text("".join(rows), encoding="utf-8")

    music = video_dir / "music"
    music.mkdir(parents=True, exist_ok=True)
    if not _has_any(music, _MUSIC_EXTS):
        _write_sine_wav(music / "bed.wav", 44100, 5.0)

    seed_voice_norm(video_dir)
    _seed_captions(video_dir)
    _seed_branding(video_dir)
