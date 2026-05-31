import json
from pathlib import Path
from types import SimpleNamespace

from lantern import fixtures
from lantern.commands import gate_video
from lantern.gate import clip_passes


def test_clip_passes_reflects_bench_auto_pass() -> None:
    # The verdict is exactly the bench harness's auto_pass (no duplicated logic).
    assert clip_passes(SimpleNamespace(auto_pass=True)) is True
    assert clip_passes(SimpleNamespace(auto_pass=False)) is False


def test_gate_approves_good_and_rejects_frozen(tmp_path: Path) -> None:
    video_dir = tmp_path / "S01_gate"
    fixtures.seed_gate_fixtures(video_dir)  # real tiny mp4s: one with motion, one frozen
    report_path = gate_video(video_dir, dry_run=True)
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["shot1.mp4"]["verdict"] == "approved"
    assert report["shot2_frozen.mp4"]["verdict"] == "rejected"
    assert report["shot2_frozen.mp4"]["static_ratio"] >= 0.5
