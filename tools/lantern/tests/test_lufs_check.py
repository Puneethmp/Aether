from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from lantern.voice import VoiceGenerationError, check_audio_acceptance


def test_check_audio_acceptance_silent_file(tmp_path: Path) -> None:
    path = tmp_path / "silent.wav"
    sample_rate = 44100
    samples = int(sample_rate * 0.5)
    data = np.zeros(samples, dtype="float32")
    sf.write(str(path), data, sample_rate, format="WAV")

    # A silent file measures as -inf LUFS and must be rejected, not accepted.
    with pytest.raises(VoiceGenerationError):
        check_audio_acceptance(path)
