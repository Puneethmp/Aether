"""Video generation benchmark — drives Wan 2.2 or LTX 2.3 through ComfyUI.

Same code for both; the component, workflow template, prompt set, and target
resolution come from config. Measures runtime, GPU/VRAM, cost, automated
quality, and (later) human score, per prompt across categories.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from harness import cost
from harness.comfyui import render_workflow
from harness.config import BenchConfig, load_yaml
from harness.gpu import GpuSampler
from harness.metrics import GenerationResult
from harness.quality import analyze_video
from harness.runner import run_cases


def _load_cases(prompt_file: Path, component: str, seed: int) -> list[dict[str, Any]]:
    spec = load_yaml(prompt_file)
    cases: list[dict[str, Any]] = []
    for cat in spec["categories"]:
        for j, prompt in enumerate(cat["prompts"]):
            cases.append({
                "case_id": f"{component}_{cat['name']}_{j:02d}",
                "component": component,
                "category": cat["name"],
                "prompt": prompt,
                "seed": seed + j,
            })
    return cases


def run(
    cfg: BenchConfig,
    backend: Any,
    component: str,
    workflow_file: Path,
    prompt_file: Path,
    width: int,
    height: int,
    length: int,
    force: bool = False,
) -> list[dict[str, Any]]:
    template = load_yaml(workflow_file) if workflow_file.suffix in (".yaml", ".yml") else \
        __import__("json").loads(workflow_file.read_text())
    cases = _load_cases(prompt_file, component, cfg.seed)
    rate = cfg.gpu_rate_usd_per_hr

    def execute(case: dict[str, Any]) -> GenerationResult:
        res = GenerationResult(
            case_id=case["case_id"], component=component, category=case["category"],
            prompt=case["prompt"], seed=case["seed"], gpu_rate_usd_per_hr=rate,
        )
        out = cfg.artifacts_dir / component / f"{case['case_id']}.mp4"
        wf = render_workflow(
            template, prompt=case["prompt"].replace('"', "'"), seed=case["seed"],
            width=width, height=height, length=length,
        )
        t0 = time.time()
        with GpuSampler() as sampler:
            try:
                backend.generate(wf, out)
                res.runtime_s = round(time.time() - t0, 3)
                res.gpu = sampler.stats()
                res.output_path = str(out)
                res.quality_auto = analyze_video(out, target_w=width, target_h=height)
                res.status = "success" if out.exists() else "failure"
                if res.status == "success" and not res.quality_auto.auto_pass:
                    res.failure_reason = "auto-quality gate failed"
            except Exception as e:
                res.runtime_s = round(time.time() - t0, 3)
                res.gpu = sampler.stats()
                res.status = "failure"
                res.failure_reason = f"{type(e).__name__}: {e}"
        res.cost_usd = cost.gpu_cost_usd(res.runtime_s, rate)
        return res

    return run_cases(component, cases, execute, cfg.results_dir, force=force)
