#!/usr/bin/env python3
"""Aether GPU validation harness — single entrypoint.

Usage:
  python run.py all          --config config/benchmark.yaml [--dry-run]
  python run.py wan22        --config config/benchmark.yaml [--dry-run] [--force]
  python run.py ltx          --config config/benchmark.yaml [--dry-run]
  python run.py tts          --config config/benchmark.yaml [--dry-run]
  python run.py reliability  --config config/benchmark.yaml [--jobs 200] [--restart-at 100]
  python run.py report       --config config/benchmark.yaml      # aggregate + decide only

--dry-run swaps in mock backends that emit real (tiny) artifacts, so the whole
pipeline runs with zero GPU/models. Prove the harness, THEN rent the GPU.
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

from benchmarks import bench_kokoro, bench_reliability, bench_video
from harness import decision
from harness.aggregate import summarize_audio, summarize_video
from harness.config import BenchConfig, load_config, load_yaml
from harness.logging_setup import setup_logging
from harness.report import write_report

HERE = Path(__file__).parent
log = logging.getLogger("bench")


def _video_backend(cfg: BenchConfig, dry_run: bool):
    if dry_run:
        from harness.mock import MockComfyUI
        return MockComfyUI()
    from harness.comfyui import ComfyUIClient
    return ComfyUIClient(cfg.comfyui_url, cfg.poll_timeout_s, cfg.poll_interval_s, cfg.comfyui_restart_cmd)


def _tts_engines(cfg: BenchConfig, dry_run: bool):
    if dry_run:
        from harness.mock import MockTTS
        k, m, e = MockTTS(rtf=0.05), MockTTS(rtf=0.12), MockTTS(rtf=0.30)
        return {"kokoro": k.synth, "melotts": m.synth, "elevenlabs": e.synth}
    import os
    return {
        "kokoro": bench_kokoro._kokoro_synth(),
        "melotts": bench_kokoro._melo_synth(),
        "elevenlabs": bench_kokoro._eleven_synth(os.environ.get("ELEVENLABS_API_KEY")),
    }


def cmd_wan22(cfg, args):
    return bench_video.run(
        cfg, _video_backend(cfg, args.dry_run), "wan22",
        HERE / "workflows" / "wan22_t2v.json", HERE / "config/prompts/wan22.yaml",
        width=1080, height=1920, length=49, force=args.force,
    )


def cmd_ltx(cfg, args):
    return bench_video.run(
        cfg, _video_backend(cfg, args.dry_run), "ltx",
        HERE / "workflows" / "ltx_t2v_vertical.json", HERE / "config/prompts/ltx.yaml",
        width=1080, height=1920, length=49, force=args.force,
    )


def cmd_tts(cfg, args):
    return bench_kokoro.run(
        cfg, HERE / "config/prompts/kokoro.yaml",
        _tts_engines(cfg, args.dry_run), force=args.force,
    )


def cmd_reliability(cfg, args):
    backend = _video_backend(cfg, args.dry_run)
    wf_path = HERE / "workflows" / "ltx_t2v_vertical.json"
    wf = json.loads(wf_path.read_text())
    return bench_reliability.run(
        cfg, backend, wf, jobs=args.jobs, restart_at=args.restart_at,
    )


def build_report(cfg: BenchConfig) -> None:
    thresholds = load_yaml(HERE / "config/thresholds.yaml")
    sections: dict = {}
    decisions: list = []

    def load_component(name: str) -> list[dict]:
        d = cfg.results_dir / name
        return [json.loads(p.read_text()) for p in sorted(d.glob("*.json"))] if d.exists() else []

    for comp in ("wan22", "ltx"):
        rows = load_component(comp)
        if rows:
            summ = summarize_video(rows)
            sections[comp] = summ
            decisions.append(decision.evaluate(comp, summ, thresholds.get(comp, [])))

    tts_rows: list[dict] = []
    for d in (cfg.results_dir).glob("tts_*"):
        tts_rows += [json.loads(p.read_text()) for p in d.glob("*.json")]
    if tts_rows:
        audio = summarize_audio(tts_rows)
        sections["tts"] = audio
        # decision keyed on kokoro (the primary)
        kok = audio.get("kokoro", {})
        decisions.append(decision.evaluate("kokoro", kok, thresholds.get("kokoro", [])))

    rel_path = cfg.results_dir / "reliability" / "reliability.json"
    if rel_path.exists():
        rel = json.loads(rel_path.read_text())
        rel.pop("samples", None)  # keep report compact
        sections["comfyui_reliability"] = rel
        decisions.append(decision.evaluate("comfyui", rel, thresholds.get("comfyui", [])))

    out = Path(cfg.raw.get("results_root", "results")) / "report"
    path = write_report(out, cfg.config_hash(), cfg.gpu_tier, cfg.gpu_rate_usd_per_hr, sections, decisions)
    log.info("report → %s", path)
    print("\n=== VERDICTS ===")
    for d in decisions:
        print(f"  {d['component']:10} {d['verdict']}"
              + (f"  (failed: {', '.join(d['failed_critical'] + d['failed_warn'])})"
                 if d['failed_critical'] or d['failed_warn'] else ""))


def main() -> None:
    p = argparse.ArgumentParser(description="Aether GPU validation harness")
    p.add_argument("command", choices=["all", "wan22", "ltx", "tts", "reliability", "report"])
    p.add_argument("--config", default=str(HERE / "config/benchmark.yaml"))
    p.add_argument("--dry-run", action="store_true", help="mock backends, zero GPU")
    p.add_argument("--force", action="store_true", help="re-run completed cases")
    p.add_argument("--jobs", type=int, default=200, help="reliability job count")
    p.add_argument("--restart-at", type=int, default=None, help="fire a restart at this job index")
    args = p.parse_args()

    cfg = load_config(args.config)
    setup_logging(Path(cfg.raw.get("results_root", "results")), cfg.raw.get("log_level", "INFO"))
    log.info("config hash %s · gpu %s ($%.2f/hr) · dry_run=%s",
             cfg.config_hash(), cfg.gpu_tier, cfg.gpu_rate_usd_per_hr, args.dry_run)

    if args.command in ("wan22", "all"):
        cmd_wan22(cfg, args)
    if args.command in ("ltx", "all"):
        cmd_ltx(cfg, args)
    if args.command in ("tts", "all"):
        cmd_tts(cfg, args)
    if args.command in ("reliability", "all"):
        cmd_reliability(cfg, args)
    build_report(cfg)


if __name__ == "__main__":
    main()
