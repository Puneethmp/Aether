"""Exercises the REAL production gate: analyze_video (black-frame / static_ratio /
resolution) -> clip_passes -> the approve/reject file move. Deterministic, cv2 +
numpy only, no GPU, no external services."""

import json
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pytest

from lantern.gate import gate_video

W, H, FPS, FRAMES = 1080, 1920, 24, 16


def _write_clip(path: Path, kind: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    base = np.random.RandomState(0).randint(20, 230, (H, W, 3), dtype=np.uint8)
    for i in range(FRAMES):
        if kind == "black":
            frame = np.zeros((H, W, 3), dtype=np.uint8)
        elif kind == "frozen":
            frame = base
        else:  # "motion"
            frame = ((base.astype(int) + (i * 7) % 255) % 255).astype(np.uint8)
        writer.write(frame)
    writer.release()


@pytest.fixture
def gated(tmp_path: Path) -> tuple[Path, dict[str, Any]]:
    video_dir = tmp_path / "S01_detect"
    raw = video_dir / "clips" / "raw"
    _write_clip(raw / "black.mp4", "black")
    _write_clip(raw / "frozen.mp4", "frozen")
    _write_clip(raw / "motion.mp4", "motion")
    report_path = gate_video(video_dir, dry_run=False)
    report = json.loads(report_path.read_text(encoding="utf-8"))
    return video_dir, report


def test_black_clip_rejected(gated: tuple[Path, dict[str, Any]]) -> None:
    video_dir, report = gated
    assert (video_dir / "clips" / "rejected" / "black.mp4").exists()
    assert report["black.mp4"]["verdict"] == "rejected"
    assert report["black.mp4"]["black_frame"] is True


def test_frozen_clip_rejected(gated: tuple[Path, dict[str, Any]]) -> None:
    video_dir, report = gated
    assert (video_dir / "clips" / "rejected" / "frozen.mp4").exists()
    assert report["frozen.mp4"]["verdict"] == "rejected"
    assert report["frozen.mp4"]["static_ratio"] >= 0.5


def test_motion_clip_approved(gated: tuple[Path, dict[str, Any]]) -> None:
    video_dir, report = gated
    assert (video_dir / "clips" / "approved" / "motion.mp4").exists()
    assert not list((video_dir / "clips" / "raw").glob("*.mp4"))  # all moved out of raw
    assert report["motion.mp4"]["verdict"] == "approved"
    assert report["motion.mp4"]["resolution_ok"] is True
