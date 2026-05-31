from types import SimpleNamespace

from lantern.gate import clip_passes


def test_clip_passes_when_quality_is_good() -> None:
    quality = SimpleNamespace(
        resolution_ok=True,
        black_frame=False,
        corrupt=False,
        static_ratio=0.3,
        temporal_variance=2.0,
    )
    assert clip_passes(quality)


def test_clip_fails_on_black_or_static() -> None:
    quality = SimpleNamespace(
        resolution_ok=True,
        black_frame=True,
        corrupt=False,
        static_ratio=0.3,
        temporal_variance=2.0,
    )
    assert not clip_passes(quality)

    quality = SimpleNamespace(
        resolution_ok=True,
        black_frame=False,
        corrupt=False,
        static_ratio=0.6,
        temporal_variance=2.0,
    )
    assert not clip_passes(quality)
