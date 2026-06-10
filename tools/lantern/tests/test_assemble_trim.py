"""Audit defect #1 regression: assembly must trim each approved clip to its
shotlist window (``start_s``/``end_s``) instead of bare-concatenating full clips.

The fix (commit ea67912) lives in ``_build_segments`` (window = ``end_s-start_s``,
else the gap to the next shot's ``start_s``, else natural length) and is applied
by ``FFmpegMediaTool.trim_concat`` via ``trim=0:duration``. Two layers of proof:

* a pure unit test on ``_build_segments`` for the window math, and
* an ffmpeg-gated end-to-end test that builds tiny real clips, runs the real
  ``trim_concat``, and ffprobes the output duration ≈ sum of trimmed windows
  (±0.5 s). The second test skips automatically when ffmpeg is absent.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from lantern.assemble import _build_segments
from lantern.backends import FFmpegMediaTool
from lantern.models import ShotList

FFMPEG = shutil.which("ffmpeg")
FFPROBE = shutil.which("ffprobe")


def _make_clips(approved: Path, clip_ids: list[str]) -> None:
    approved.mkdir(parents=True, exist_ok=True)
    for cid in clip_ids:
        (approved / f"{cid}.mp4").write_bytes(b"")  # existence is all _build_segments checks


def test_build_segments_trims_to_shotlist_windows(tmp_path: Path) -> None:
    shotlist = ShotList.model_validate(
        [
            {"clip_id": "shot1", "start_s": 0.0, "end_s": 3.0},  # explicit window 3.0s
            {"clip_id": "shot2", "start_s": 3.0},                 # gap to next: 5.0-3.0 = 2.0s
            {"clip_id": "shot3", "start_s": 5.0},                 # final, no end_s -> natural (None)
        ]
    )
    _make_clips(tmp_path / "clips" / "approved", ["shot1", "shot2", "shot3"])

    segments = _build_segments(tmp_path, shotlist)
    durations = [d for _, d in segments]

    assert durations == [3.0, 2.0, None]
    finite = [d for d in durations if d is not None]
    assert sum(finite) == pytest.approx(5.0, abs=0.001)


def test_build_segments_drops_nonpositive_window_to_natural(tmp_path: Path) -> None:
    # Equal start_s on adjacent shots => zero/negative window must fall back to None,
    # never a negative trim that ffmpeg would reject.
    shotlist = ShotList.model_validate(
        [
            {"clip_id": "a", "start_s": 2.0, "end_s": 2.0},
            {"clip_id": "b", "start_s": 2.0},
        ]
    )
    _make_clips(tmp_path / "clips" / "approved", ["a", "b"])
    segments = _build_segments(tmp_path, shotlist)
    assert segments[0][1] is None


@pytest.mark.skipif(not (FFMPEG and FFPROBE), reason="ffmpeg/ffprobe not on PATH")
def test_trim_concat_output_duration_matches_sum(tmp_path: Path) -> None:
    # Three 5s source clips; trim windows 3.0 + 2.0 + 1.5 = 6.5s expected.
    sources = []
    for i in range(3):
        src = tmp_path / f"src{i}.mp4"
        subprocess.run(
            [FFMPEG, "-y", "-f", "lavfi", "-i", "testsrc=size=320x568:rate=24:duration=5",
             "-pix_fmt", "yuv420p", str(src)],
            check=True, capture_output=True,
        )
        sources.append(src)

    segments = [(sources[0], 3.0), (sources[1], 2.0), (sources[2], 1.5)]
    out = tmp_path / "timeline.mp4"
    FFmpegMediaTool().trim_concat(segments, out)
    assert out.exists()

    probe = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "json", str(out)],
        check=True, capture_output=True, text=True,
    )
    duration = float(json.loads(probe.stdout)["format"]["duration"])
    assert duration == pytest.approx(6.5, abs=0.5)
