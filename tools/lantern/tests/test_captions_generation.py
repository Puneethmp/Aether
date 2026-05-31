from pathlib import Path

from lantern.backends import MockTranscriber, _word_timings_from_whisperx
from lantern.captions import GOLD, WHITE, generate_captions, group_words, render_ass


def test_dry_run_captions_via_mock_transcriber(tmp_path: Path) -> None:
    video_dir = tmp_path / "S01_test"
    (video_dir / "voice").mkdir(parents=True)
    (video_dir / "script.md").write_text("Hello world this is lantern", encoding="utf-8")
    (video_dir / "voice" / "S01_test_vo_norm.wav").write_text("dummy", encoding="utf-8")

    ass_path, srt_path = generate_captions(video_dir, MockTranscriber())
    assert ass_path.exists()
    assert srt_path.exists()
    text = ass_path.read_text(encoding="utf-8")
    assert "Dialogue:" in text
    assert '"' not in text
    assert GOLD in text


def test_fake_whisperx_timing_and_gold_override() -> None:
    fake_whisperx = {
        "segments": [
            {
                "words": [
                    {"word": "Come", "start": 0.00, "end": 0.30},
                    {"word": "closer", "start": 0.30, "end": 0.80},
                    {"word": "now", "start": 0.80, "end": 1.10},
                ]
            }
        ]
    }
    words = _word_timings_from_whisperx(fake_whisperx)
    assert [w.word for w in words] == ["Come", "closer", "now"]

    ass = render_ass(group_words(words))
    dialogue = [line for line in ass.splitlines() if line.startswith("Dialogue:")]
    # One line per word, each timed to that word being spoken.
    assert len(dialogue) == 3
    assert dialogue[0].split(",")[1] == "0:00:00.00"  # "Come" starts at 0.00
    assert dialogue[1].split(",")[2] == "0:00:00.80"  # "closer" ends at 0.80
    assert dialogue[2].split(",")[1] == "0:00:00.80"  # "now" starts at 0.80
    # The active word carries the gold override, reset to white afterwards.
    assert f"{{\\c{GOLD}}}Come{{\\c{WHITE}}}" in dialogue[0]
    assert f"{{\\c{GOLD}}}closer{{\\c{WHITE}}}" in dialogue[1]
