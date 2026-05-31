from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import yaml


def run_command(args: list[str], capture_output: bool = True) -> tuple[int, str, str]:
    process = subprocess.run(
        args,
        capture_output=capture_output,
        text=True,
        check=False,
    )
    stdout = process.stdout or ""
    stderr = process.stderr or ""
    return process.returncode, stdout, stderr


def load_yaml(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
