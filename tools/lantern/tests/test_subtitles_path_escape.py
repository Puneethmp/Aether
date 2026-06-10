"""Real-mode regression: ffmpeg's ``subtitles=`` filter parses ``:`` as an option
separator, so a Windows drive colon (``C:/...``) breaks the burn-in. Surfaced by
the real-mode smoke test; ``_escape_subtitles_path`` escapes the colon and quotes
the value, staying a no-op on POSIX paths so production (Linux) is unaffected.
"""

from __future__ import annotations

from pathlib import PurePosixPath, PureWindowsPath

from lantern.backends import _escape_subtitles_path


def test_windows_drive_colon_is_escaped_and_quoted() -> None:
    out = _escape_subtitles_path(PureWindowsPath(r"C:\tmp\caps\S90.ass"))
    assert out == r"'C\:/tmp/caps/S90.ass'"
    assert out.startswith("'") and out.endswith("'")
    # the only colon left must be the escaped drive colon
    assert ":" not in out.replace(r"\:", "")


def test_posix_path_has_no_colon_to_escape() -> None:
    out = _escape_subtitles_path(PurePosixPath("/srv/aether/caps/S90.ass"))
    assert out == "'/srv/aether/caps/S90.ass'"
    assert "\\:" not in out  # nothing to escape on Linux
