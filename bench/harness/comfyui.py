"""ComfyUI client + workflow templating + a mock for --dry-run.

Production video generation runs THROUGH ComfyUI's HTTP queue API (the same path
the real pipeline will use), so benchmarking the API end-to-end is faithful.

Workflow templating: we string-substitute placeholders in an exported API-format
workflow JSON (%prompt%, %seed%, %width%, %height%, %length%). This works with
ANY node graph the user exports, so we never hard-code a fragile node layout.
"""

from __future__ import annotations

import json
import subprocess
import time
import uuid
from pathlib import Path
from typing import Any, Protocol

import httpx


def render_workflow(template: dict[str, Any], **subs: Any) -> dict[str, Any]:
    """Replace %key% placeholders anywhere in the serialized workflow."""
    text = json.dumps(template)
    for k, v in subs.items():
        text = text.replace(f"%{k}%", str(v))
    return json.loads(text)


class GenBackend(Protocol):
    def health(self) -> bool: ...
    def generate(self, workflow: dict[str, Any], out_path: Path) -> Path: ...
    def restart(self) -> float: ...


class ComfyUIClient:
    def __init__(
        self,
        base_url: str,
        poll_timeout_s: int = 600,
        poll_interval_s: float = 1.0,
        restart_cmd: str = "",
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.poll_timeout_s = poll_timeout_s
        self.poll_interval_s = poll_interval_s
        self.restart_cmd = restart_cmd
        self.client_id = uuid.uuid4().hex
        self._http = httpx.Client(timeout=30.0)

    def health(self) -> bool:
        try:
            r = self._http.get(f"{self.base_url}/system_stats")
            return r.status_code == 200
        except Exception:
            return False

    def generate(self, workflow: dict[str, Any], out_path: Path) -> Path:
        """Queue a workflow, wait for completion, download the first output file.

        Raises on timeout, ComfyUI error status, or no output produced (so the
        runner records it as a failure rather than a silent pass).
        """
        prompt_id = self._queue(workflow)
        outputs = self._wait(prompt_id)
        files = self._collect_files(outputs)
        if not files:
            raise RuntimeError("ComfyUI produced no output files")
        filename, subfolder, ftype = files[0]
        data = self._http.get(
            f"{self.base_url}/view",
            params={"filename": filename, "subfolder": subfolder, "type": ftype},
        ).content
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(data)
        return out_path

    def _queue(self, workflow: dict[str, Any]) -> str:
        r = self._http.post(
            f"{self.base_url}/prompt",
            json={"prompt": workflow, "client_id": self.client_id},
        )
        if r.status_code != 200:
            raise RuntimeError(f"queue failed {r.status_code}: {r.text[:300]}")
        return r.json()["prompt_id"]

    def _wait(self, prompt_id: str) -> dict[str, Any]:
        deadline = time.time() + self.poll_timeout_s
        while time.time() < deadline:
            r = self._http.get(f"{self.base_url}/history/{prompt_id}")
            hist = r.json()
            if prompt_id in hist:
                entry = hist[prompt_id]
                status = entry.get("status", {})
                if status.get("status_str") == "error" or status.get("completed") is False:
                    raise RuntimeError(f"ComfyUI error: {json.dumps(status)[:300]}")
                return entry.get("outputs", {})
            time.sleep(self.poll_interval_s)
        raise TimeoutError(f"ComfyUI job {prompt_id} exceeded {self.poll_timeout_s}s")

    @staticmethod
    def _collect_files(outputs: dict[str, Any]) -> list[tuple[str, str, str]]:
        files: list[tuple[str, str, str]] = []
        for node in outputs.values():
            for key in ("gifs", "videos", "images"):
                for item in node.get(key, []):
                    files.append(
                        (item["filename"], item.get("subfolder", ""), item.get("type", "output"))
                    )
        return files

    def restart(self) -> float:
        """Restart ComfyUI via the configured command; return recovery seconds."""
        if not self.restart_cmd:
            raise RuntimeError("No comfyui.restart_cmd configured")
        t0 = time.time()
        subprocess.run(self.restart_cmd, shell=True, check=False)
        while time.time() - t0 < 180:
            if self.health():
                return round(time.time() - t0, 2)
            time.sleep(2.0)
        raise TimeoutError("ComfyUI did not recover within 180s")
