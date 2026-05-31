"""ComfyUI reliability benchmark.

Runs N sequential generations (long-duration), tracks VRAM/RSS growth (memory
leak slope), counts failures (MTBF), optionally fires a mid-run restart and
measures recovery, then reports production-viability inputs.

Queue stress: optionally submit `concurrency` jobs back-to-back without waiting
for warm-up, to see if the queue degrades.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import psutil

from harness.comfyui import render_workflow
from harness.config import BenchConfig
from harness.gpu import current_vram_mb
from harness.metrics import ReliabilitySample, write_result


def _slope(xs: list[float]) -> float:
    """Least-squares slope of y over index (MB per job)."""
    n = len(xs)
    if n < 2:
        return 0.0
    mx = (n - 1) / 2
    my = sum(xs) / n
    num = sum((i - mx) * (xs[i] - my) for i in range(n))
    den = sum((i - mx) ** 2 for i in range(n))
    return round(num / den, 3) if den else 0.0


def run(
    cfg: BenchConfig,
    backend: Any,
    workflow: dict[str, Any],
    jobs: int = 200,
    restart_at: int | None = None,
    width: int = 1080,
    height: int = 1920,
    length: int = 49,
) -> dict[str, Any]:
    proc = psutil.Process()
    samples: list[ReliabilitySample] = []
    vram_series: list[float] = []
    rss_series: list[float] = []
    failures = 0
    gaps: list[int] = []
    last_fail = -1
    recovery_s: float | None = None
    out_dir = cfg.results_dir / "reliability"
    out_dir.mkdir(parents=True, exist_ok=True)

    for i in range(jobs):
        if restart_at is not None and i == restart_at:
            try:
                recovery_s = backend.restart()
            except Exception as e:  # noqa: BLE001
                recovery_s = -1.0
                print(f"restart failed: {e}")
        wf = render_workflow(workflow, prompt="reliability probe abstract motion",
                             seed=1000 + i, width=width, height=height, length=length)
        out = cfg.artifacts_dir / "reliability" / f"job_{i:04d}.mp4"
        t0 = time.time()
        status = "success"
        reason = ""
        try:
            backend.generate(wf, out)
        except Exception as e:  # noqa: BLE001
            status = "failure"
            reason = f"{type(e).__name__}: {e}"
            failures += 1
            if last_fail >= 0:
                gaps.append(i - last_fail)
            last_fail = i
        runtime = round(time.time() - t0, 3)
        vram = current_vram_mb()
        rss = round(proc.memory_info().rss / 1e6, 1)
        vram_series.append(vram)
        rss_series.append(rss)
        samples.append(ReliabilitySample(i, time.time(), status, runtime, vram, rss, reason))
        if i % 25 == 0:
            print(f"  reliability {i}/{jobs} status={status} vram={vram:.0f}MB rss={rss:.0f}MB")

    mtbf_jobs = round(sum(gaps) / len(gaps), 1) if gaps else (jobs if failures == 0 else jobs / max(1, failures))
    report = {
        "component": "comfyui",
        "jobs": jobs,
        "failures": failures,
        "failure_rate": round(failures / jobs, 4) if jobs else 0.0,
        "mtbf_jobs": mtbf_jobs,
        "vram_leak_mb_per_job": _slope(vram_series),
        "rss_leak_mb_per_job": _slope(rss_series),
        "vram_start_mb": vram_series[0] if vram_series else 0.0,
        "vram_end_mb": vram_series[-1] if vram_series else 0.0,
        "rss_start_mb": rss_series[0] if rss_series else 0.0,
        "rss_end_mb": rss_series[-1] if rss_series else 0.0,
        "restart_recovery_s": recovery_s,
        "samples": [s.__dict__ for s in samples],
    }
    write_result(out_dir / "reliability.json", report)
    return report
