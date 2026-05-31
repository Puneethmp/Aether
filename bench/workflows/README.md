# Workflow templates

The two `.json` files here are **ComfyUI API-format workflows** with placeholders
the harness substitutes per generation:

| placeholder | meaning |
|---|---|
| `%prompt%` | the positive text prompt |
| `%seed%` | the sampler seed (recorded for reproducibility) |
| `%width%` / `%height%` | output resolution (1080 / 1920) |
| `%length%` | frame count |

## You MUST replace these with your own exported workflow

The included files are **minimal skeletons**, not guaranteed to match your
ComfyUI install — node class names differ across LTX/Wan custom-node versions.
Before a real (non-`--dry-run`) run:

1. Build the generation workflow in the ComfyUI UI with your installed LTX-2.3 /
   Wan 2.2 nodes until it produces a good clip manually.
2. **Settings → enable "Dev mode"**, then **Save (API Format)**.
3. Open the saved JSON and replace the literal prompt text with `%prompt%`, the
   seed with `%seed%`, width/height with `%width%`/`%height%`, and the frame
   count with `%length%`.
4. Save as `wan22_t2v.json` / `ltx_t2v_vertical.json` here.

The harness posts this JSON to ComfyUI's `/prompt` endpoint exactly as the
production pipeline will — so whatever you benchmark is what you'll ship.

`--dry-run` ignores the node graph (it only reads `%seed%`), so you can validate
the whole harness before building any workflow.
