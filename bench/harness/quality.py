"""Automated, deterministic quality proxies. No model, no human — pure signal.

Video: detects the failure modes the validation report flagged — black frames,
frozen/static output (the LTX I2V tell), missing motion, wrong resolution,
corruption. Audio: clipping, silence, dropouts, pacing.

These are GATES, not taste. Human MOS is layered on top via review_cli.py.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from harness.metrics import AudioQuality, VideoQuality


def analyze_video(
    path: Path,
    target_w: int = 1080,
    target_h: int = 1920,
    sample_frames: int = 24,
    black_luma: float = 12.0,
    static_eps: float = 1.5,
) -> VideoQuality:
    import cv2

    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 0.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    q = VideoQuality(width=w, height=h, fps=round(fps, 2))
    if total <= 0 or fps <= 0:
        cap.release()
        q.corrupt = True
        return q

    q.duration_s = round(total / fps, 3)
    q.resolution_ok = (w == target_w and h == target_h)

    idxs = np.linspace(0, total - 1, min(sample_frames, total)).astype(int)
    frames: list[np.ndarray] = []
    for i in idxs:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
        ok, frame = cap.read()
        if ok and frame is not None:
            frames.append(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32))
    cap.release()
    if not frames:
        q.corrupt = True
        return q

    lumas = [float(f.mean()) for f in frames]
    q.black_frame = min(lumas) < black_luma
    # corruption heuristic: near-zero variance within a frame (flat color fill)
    q.corrupt = any(float(f.std()) < 2.0 for f in frames)

    diffs = [float(np.abs(frames[i] - frames[i - 1]).mean()) for i in range(1, len(frames))]
    if diffs:
        q.temporal_variance = round(sum(diffs) / len(diffs), 3)
        q.static_ratio = round(sum(1 for d in diffs if d < static_eps) / len(diffs), 3)

    q.auto_pass = (
        q.resolution_ok
        and not q.black_frame
        and not q.corrupt
        and q.static_ratio < 0.5
        and q.temporal_variance >= static_eps
        and q.duration_s > 0.3
    )
    return q


def analyze_audio(
    path: Path,
    char_count: int,
    clip_thresh: float = 0.99,
    silence_db: float = -40.0,
    max_gap_s: float = 1.5,
) -> AudioQuality:
    import soundfile as sf

    data, sr = sf.read(str(path))
    if data.ndim > 1:
        data = data.mean(axis=1)
    data = data.astype(np.float32)
    if data.size == 0:
        return AudioQuality(sample_rate=sr)

    peak = np.max(np.abs(data)) or 1.0
    norm = data / peak
    dur = len(data) / sr
    q = AudioQuality(duration_s=round(dur, 3), sample_rate=int(sr))
    q.clipping_ratio = round(float(np.mean(np.abs(norm) >= clip_thresh)), 5)

    floor = 10 ** (silence_db / 20.0)
    silent = np.abs(norm) < floor
    q.silence_ratio = round(float(np.mean(silent)), 4)
    q.max_silence_gap_s = round(_longest_run(silent) / sr, 3)
    q.sec_per_char = round(dur / char_count, 5) if char_count else 0.0

    q.auto_pass = (
        dur > 0.2
        and q.clipping_ratio < 0.01
        and q.silence_ratio < 0.6
        and q.max_silence_gap_s < max_gap_s
    )
    return q


def _longest_run(mask: np.ndarray) -> int:
    best = cur = 0
    for v in mask:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best
