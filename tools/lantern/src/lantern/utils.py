from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

import yaml


class MissingBinaryError(RuntimeError):
    pass


def run_command(
    args: list[str], capture_output: bool = True, timeout: int = 600
) -> tuple[int, str, str]:
    try:
        process = subprocess.run(
            args,
            capture_output=capture_output,
            text=True,
            check=False,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        # Non-zero sentinel so callers handle it like any other failure (they
        # already raise on a non-zero code) — no caller changes needed.
        return (124, "", f"command timed out after {timeout}s: {args[0]}")
    stdout = process.stdout or ""
    stderr = process.stderr or ""
    return process.returncode, stdout, stderr


def require_binaries(names: list[str]) -> None:
    """Raise if any required binary is absent from PATH, so a real run fails fast
    with a clear message instead of a confusing mid-pipeline subprocess error."""
    missing = [name for name in names if shutil.which(name) is None]
    if missing:
        raise MissingBinaryError(
            f"Required binary not found on PATH: {', '.join(missing)}. Install it and retry."
        )


def load_yaml(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
