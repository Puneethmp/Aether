from pathlib import Path

from lantern.captions import generate_captions


def test_generate_captions_dry_run_creates_files(tmp_path: Path) -> None:
    video_dir = tmp_path / "S01_test"
    voice_dir = video_dir / "voice"
    video_dir.mkdir(parents=True)
    voice_dir.mkdir(parents=True)
    script_path = video_dir / "script.md"
    script_path.write_text("Hello world. This is a dry-run caption test.", encoding="utf-8")
    (voice_dir / "S01_test_vo_norm.wav").write_text("dummy", encoding="utf-8")

    ass_path, srt_path = generate_captions(video_dir, dry_run=True)
    assert ass_path.exists()
    assert srt_path.exists()
    text = ass_path.read_text(encoding="utf-8")
    assert "Dialogue:" in text
    assert "\"" not in text
