#!/usr/bin/env bash
# Thin launcher for the real-mode lantern smoke test (operational logic lives in
# smoke_real.py — CLAUDE.md §2.1 keeps Bash to launchers, Python to operations).
#
# Prepends a static ffmpeg to PATH if one isn't already present, then runs the
# Python harness from the repo root so the .env creds resolve. Pass-through args
# (e.g. --fresh-voice) are forwarded.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if ! command -v ffmpeg >/dev/null 2>&1; then
  FF_BIN="$(find /c/tmp/ffmpeg c:/tmp/ffmpeg 2>/dev/null -name ffmpeg.exe -print -quit || true)"
  if [ -n "${FF_BIN:-}" ]; then
    export PATH="$(dirname "$FF_BIN"):$PATH"
  fi
fi

# Prefer the ASR venv (Python 3.13: lantern + torch + WhisperX) so the real
# captions stage works; fall back to the Phase-0 venv (3.14, no WhisperX) which
# is fine for assembly-only / surrogate runs. Override with PYTHON=...
if [ -n "${PYTHON:-}" ]; then
  :
elif [ -x "$REPO_ROOT/.venv-asr/Scripts/python.exe" ]; then
  PYTHON="$REPO_ROOT/.venv-asr/Scripts/python.exe"
else
  PYTHON="$REPO_ROOT/.venv-phase0/Scripts/python.exe"
fi
exec "$PYTHON" "$REPO_ROOT/scripts/smoke_real.py" "$@"
