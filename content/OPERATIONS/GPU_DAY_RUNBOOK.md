# The Lantern Tales — GPU-Day Runbook (validate + produce Short 01)

**One sitting, ~$5–10, ~4–6 hours.** Two outcomes by the end: (1) your **four real numbers** measured on your own hardware (replacing the community benchmarks), and (2) **Short 01 produced** end-to-end as the first real asset. Stop the pod the moment you're done — idle GPU is the only way this day gets expensive.

> Everything the harness/CLI needs already exists in the repo (now public, so cloneable): `bench/` (benchmark harness), `tools/lantern/` (production CLI, green), `content/week1/SCRIPTS_AND_PRODUCTION.md` (Short 01 script + scene prompts).

---

## The four numbers you're here to capture
| # | Number | Source | Pass bar (from validation) |
|---|--------|--------|----------------------------|
| 1 | LTX‑2.3 produces acceptable **1080×1920 vertical** | `bench` LTX run + human review | clears the "no obvious AI artifacts" bar on slow/abstract content |
| 2 | **Wan 2.2 sec/clip** on your GPU | `bench` Wan run | economical enough at your budget (cost/clip in the report) |
| 3 | **Accept-rate per category** (re-roll multiplier) | `bench` report `auto_pass_rate` + human score | ≥ ~60% so cost-per-accepted-asset is sane |
| 4 | **Kokoro RTF** on this box | `bench` tts run | ≤ 1.0 (real-time or faster) |

---

## Pre-flight (before you spin anything up — do on your laptop)
- [ ] Short 01 script + the 6 scene prompts open (`content/week1/SCRIPTS_AND_PRODUCTION.md` → "SHORT 01").
- [ ] Brand assets ready (or accept placeholders for v1): the 1.5s lantern sting + the end name-card (for `lantern assemble`). v1 can ship without them — assemble works, just skips the splice.
- [ ] ElevenLabs key + hero voice ID (or plan to use Kokoro for v1 voice).
- [ ] A RunPod account with ~$15 credit loaded.
- [ ] Decide the GPU (see Phase A).

---

## Phase A — Provision the pod (~15 min)
- [ ] **GPU choice** — for a validation day on a budget, pick a **48 GB** card so FP8 LTX‑2.3 and Wan TI2V‑5B both fit with headroom:
  - **A40 48 GB (~$0.44/hr on-demand)** — cheapest 48 GB; best value for the day.
  - **L40S 48 GB (~$0.86/hr)** — faster; pick if you want quicker iteration.
  - (Skip 24 GB cards for day 1 — Wan on 24 GB is painfully slow and you'll fight VRAM.)
- [ ] **Template** — deploy a **ComfyUI** community template (e.g. an "AI-Dock / ComfyUI" image) so ComfyUI is pre-installed; saves 30+ min. Otherwise a CUDA/PyTorch base + manual install.
- [ ] **Disk** — ≥ 60 GB container/volume (the video models are large). A persistent **network volume** is optional for one day; attach one only if you'll come back.
- [ ] Deploy → open the pod's **web terminal** and the **ComfyUI port (8188)** via RunPod's "Connect" proxy.

## Phase B — Setup (~45–60 min, mostly model downloads)
On the pod terminal:
- [ ] Clone the repo (it's public):
  ```bash
  git clone https://github.com/Puneethmp/Aether.git && cd Aether
  ```
- [ ] Start (or confirm) ComfyUI is running:
  ```bash
  cd /workspace/ComfyUI && python main.py --listen 0.0.0.0 --port 8188   # path per your template
  ```
- [ ] **Download models** into `ComfyUI/models/` per each model card (filenames/folders change with versions — follow the card, don't guess):
  - LTX‑2.3 (distilled FP8 variant) — Hugging Face `Lightricks/LTX-2.3` → `models/checkpoints` (+ text encoder/VAE as the card specifies).
  - Wan 2.2 **TI2V‑5B** — HF `Wan-AI/Wan2.2-TI2V-5B` → diffusion model + `umt5` text encoder + Wan VAE into the folders the card lists.
  Use `huggingface-cli download <repo> <file> --local-dir models/<folder>`.
- [ ] **Custom nodes** (ComfyUI Manager → install): the LTX nodes (`ComfyUI-LTXVideo`), Wan support (native or `ComfyUI-WanVideoWrapper`), and **VHS_VideoCombine** (mp4 output). Restart ComfyUI.
- [ ] **Build + test one workflow per model in the ComfyUI UI** until each produces a good ~5s 1080×1920 clip from a text prompt. THEN **Save (API Format)** and drop them in the repo as:
  - `bench/workflows/ltx_t2v_vertical.json`
  - `bench/workflows/wan22_t2v.json`
  Replace the literal prompt/seed/width/height/length with the placeholders `%prompt% %seed% %width% %height% %length%` (see `bench/workflows/README.md`). *This is the one genuinely manual step — the harness drives whatever you export.*
- [ ] Python deps for the harness + Kokoro:
  ```bash
  pip install -r bench/requirements.txt
  pip install kokoro soundfile
  ```

## Phase C — Capture the four numbers (~1–1.5 hr)
- [ ] Edit `bench/config/benchmark.yaml`: set `comfyui.url: http://127.0.0.1:8188`, `gpu.tier: a40_48gb` (or `l40s_48gb`), and `comfyui.restart_cmd` (e.g. `pkill -f main.py` or your supervisor's restart) for the reliability test.
- [ ] Run the suite (each writes resumable per-clip metrics):
  ```bash
  cd bench
  python run.py ltx           # number 1 + 2 (speed) for LTX
  python run.py wan22         # number 2 (Wan sec/clip) + 3 (accept-rate by category)
  python run.py tts           # number 4 (Kokoro RTF)
  python run.py reliability --jobs 30 --restart-at 15   # ComfyUI leak/restart behavior
  ```
- [ ] **Human-review the emotional bar** the auto-gate can't judge:
  ```bash
  python review/review_cli.py --component ltx
  python review/review_cli.py --component wan22
  python review/review_cli.py --component tts_kokoro
  ```
- [ ] Generate the verdicts:
  ```bash
  python run.py report   # → results/report/report.md
  ```
- [ ] **Record the four numbers** (table above) from `report.md`: per-clip runtime + cost, `auto_pass_rate`/`human_score_mean` per category, Kokoro `rtf_mean`, and the reliability `vram_leak_mb_per_job`. This is the evidence that turns the strategy's assumptions into fact.

## Phase D — Produce Short 01 (~1–1.5 hr)
ComfyUI generates the clips; **lantern** (now green) does voice → gate → captions → assemble.
- [ ] Scaffold + script:
  ```bash
  cd ../tools/lantern   # or wherever lantern is installed
  python -m lantern new short S01_lilitu
  ```
  Paste the Short 01 narration into `content/production/S01_lilitu/vo.txt`.
- [ ] **Generate the 6 clips** in ComfyUI from the Short 01 scene table (the prompts are in the script; Wan for the hero shots, LTX for the fast B-roll). Save each as mp4 into `content/production/S01_lilitu/clips/raw/`.
- [ ] Run the mechanical pipeline:
  ```bash
  python -m lantern gate     content/production/S01_lilitu   # sorts approved/rejected, gate_report.json
  python -m lantern voice    content/production/S01_lilitu   # ElevenLabs hero voice (or Kokoro), -14 LUFS
  python -m lantern captions content/production/S01_lilitu   # WhisperX word-timed gold captions
  ```
- [ ] Write `content/production/S01_lilitu/shotlist.yaml` (ordered approved clip ids + `start_s`/`end_s` to the VO), then:
  ```bash
  python -m lantern assemble content/production/S01_lilitu   # → exports/mythology_<date>_lilitu_v1.mp4
  ```

## Phase E — QA, save, teardown (~30 min)
- [ ] **QA per the runbook Phase 5** (`content/OPERATIONS/PRODUCTION_RUNBOOK.md`): watch the full export — first 3s is pure hook, captions synced, no black/warble frames, −14 LUFS, AI disclosure planned.
- [ ] **Save your outputs off the pod** — push the export + `bench/results/report.md` to the repo (or download them). Pods are ephemeral; un-saved work dies with the pod.
- [ ] **STOP THE POD** (RunPod → Stop). Billing stops only when stopped/terminated. If you'll return, keep the network volume with the models; otherwise terminate.
- [ ] **Publish Short 01** (can be next day, from your laptop): upload to YouTube, **toggle "altered/synthetic content" = Yes**, title per the script, description + pinned CTA, then start the 7‑day retention clock.

---

## Go / No-Go read (end of day)
- **All four numbers pass** → the generation stack is validated on your hardware; proceed to produce the Week‑1 batch and let `lantern` accelerate it.
- **Quality fails (1 or 3)** → don't escalate spend; either tighten prompts/seed-lottery for the safe categories only, or reserve a paid API (Kling) for hero shots and keep LTX for bulk.
- **Speed/cost fails (2)** → drop Wan to hero-shots-only, lead with LTX, or move to RunPod **serverless Flex** for bursty batches instead of an always-on pod.

## Cost (realistic)
A40 ~$0.44/hr × ~6 hr ≈ **$2.60** GPU + storage (cents) + ElevenLabs (~$0 on Creator) ≈ **under $5**. Even on an L40S it's ~$5–7. The expensive failure mode is forgetting to stop the pod — set a phone timer.

## Gotchas (learned from the validation)
- **ComfyUI leaks memory** — the reliability test will show it; restart between big batches; treat the worker as disposable.
- **LTX image-to-video fails ~90%** — use **T2V only**; if a shot needs conditioning, prefer Wan.
- **Model filenames/folders shift between versions** — follow the HF model card, not a hard-coded path.
- **The workflow export is the only manual gluing step** — get one good clip per model in the UI first, *then* Save (API Format); the harness and `lantern` drive whatever you export.
- **Stop. The. Pod.**
