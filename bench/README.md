# Aether GPU Validation Harness

Replace community benchmarks with **our own measured data** before committing any
engineering effort to the generation pipeline. Drops onto a rented GPU box, talks
to ComfyUI's API, measures everything, and prints a **GO / CONDITIONAL GO / NO-GO**
per component.

Validates the four load-bearing assumptions from `docs/research/2026-05-P0-validation.md`:
**Wan 2.2**, **LTX 2.3**, **Kokoro TTS**, and **ComfyUI worker reliability**.

## What it measures

Per generation: success/failure, runtime, GPU + VRAM utilization, cost (wall-clock ×
RunPod $/sec), automated quality (black-frame / static-frame / motion / resolution
for video; clipping / silence / dropout / RTF for audio), throughput, and — via a
review step — a human 1–5 quality score. Reliability adds MTBF, memory-leak slope,
and restart-recovery time.

## Folder structure

```
bench/
  run.py                 # single CLI entrypoint
  config/
    benchmark.yaml       # GPU rates, ComfyUI URL, seed, paths  (edit this)
    thresholds.yaml      # pass/fail rules → GO/NO-GO            (tune this)
    prompts/             # wan22 / ltx / kokoro test sets
  workflows/             # ComfyUI API-format workflow templates (replace w/ yours)
  harness/               # framework: config, gpu, comfyui, quality, runner, cost,
                         #   aggregate, decision, report, mock (dry-run backends)
  benchmarks/            # bench_video, bench_kokoro, bench_reliability
  review/review_cli.py   # human quality scoring over generated artifacts
  results/               # artifacts + per-case metrics + report  (gitignored)
```

## Quick start

```bash
cd bench
pip install -r requirements.txt

# 1) Prove the harness with ZERO GPU (mock backends emit real tiny artifacts):
python run.py all --dry-run
#    → writes results/report/report.md with verdicts. Confirms the whole pipeline.

# 2) On the rented GPU box, with ComfyUI running + your workflows exported:
#    edit config/benchmark.yaml (comfyui.url, gpu.tier, restart_cmd)
python run.py wan22
python run.py ltx
python run.py tts
python run.py reliability --jobs 200 --restart-at 100

# 3) Score the emotional/quality bar the automated gates can't judge:
python review/review_cli.py --component wan22
python review/review_cli.py --component ltx
python review/review_cli.py --component tts_kokoro

# 4) Regenerate the report + final verdicts with human scores folded in:
python run.py report
```

## Design properties

- **Reproducible** — all knobs in YAML; seeds recorded; a config hash stamps each report.
- **Resumable** — every case writes its own result JSON; re-running skips completed
  cases. `--force` to redo. A multi-hour run survives interruption.
- **Fault-isolated** — one bad generation becomes a recorded `error`, never a crash.
- **Automated** — `python run.py all` then `report`; verdicts are computed, not eyeballed.
- **Cost-honest** — cost = measured wall-clock × the RunPod rate in config.

## The day-on-a-GPU recipe (~$5–20)

1. Spin up a RunPod pod (H100 or L40S) with ComfyUI + LTX-2.3 + Wan 2.2 + Kokoro.
2. `git clone` this repo, `cd bench`, `pip install -r requirements.txt`.
3. Export your two ComfyUI workflows (see `workflows/README.md`).
4. `python run.py all` → review → `python run.py report`.
5. Read `results/report/report.md`. The verdicts are your evidence.

## Metrics dashboard (optional)

Every `results/metrics/**/**.json` is flat and Grafana/Metabase-friendly. To watch
a long reliability run live, point Grafana at the JSON (or `jq` them into the
existing Postgres `analytics_raw` table) and chart `vram_after_mb` / `rss_after_mb`
vs job index — a rising line is the memory leak; the report's `vram_leak_mb_per_job`
is its slope. `bench.log` carries the structured run log.

## Pass/fail rules

Live in `config/thresholds.yaml` (metric, operator, value, severity). A failed
`critical` rule = **NO-GO**; a failed `warn` rule or an unmeasured metric =
**CONDITIONAL GO**; all pass = **GO**. Edit the thresholds to match your bar.

> The point of this phase: turn "community says LTX is fast / Wan is good / Kokoro
> is real-time / ComfyUI leaks" into numbers measured on *your* hardware, at *your*
> resolution, against *your* quality bar — before a line of pipeline code is written.
