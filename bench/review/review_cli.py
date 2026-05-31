#!/usr/bin/env python3
"""Human review CLI — layer MOS/quality scores onto generated artifacts.

Walks the result JSONs for a component, shows each artifact path + prompt, and
prompts for a 1-5 score (the emotional/quality bar the automated proxies can't
judge). Resumable: already-scored cases are skipped. Re-run `report` afterward.

  python review/review_cli.py --component wan22 --config config/benchmark.yaml
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from harness.config import load_config  # noqa: E402


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--component", required=True, help="wan22 | ltx | tts_kokoro | ...")
    p.add_argument("--config", default="config/benchmark.yaml")
    p.add_argument("--reviewer", default="operator")
    args = p.parse_args()

    cfg = load_config(args.config)
    d = cfg.results_dir / args.component
    files = sorted(d.glob("*.json")) if d.exists() else []
    if not files:
        print(f"No results under {d}")
        return

    pending = [f for f in files
               if json.loads(f.read_text()).get("quality_human", {}).get("score_1_5") is None]
    print(f"{len(pending)}/{len(files)} need review for '{args.component}'. "
          "Score 1 (reject) – 5 (excellent), 's' to skip, 'q' to quit.\n")

    for f in pending:
        row = json.loads(f.read_text())
        print("-" * 70)
        print(f"case   : {row['case_id']}")
        print(f"prompt : {row.get('prompt') or row.get('script_id', '')}")
        print(f"artifact: {row.get('output_path', '(none)')}")
        auto = row.get("quality_auto", {})
        print(f"auto   : pass={auto.get('auto_pass')} "
              f"static={auto.get('static_ratio')} tvar={auto.get('temporal_variance')}")
        ans = input("score 1-5 (s/q): ").strip().lower()
        if ans == "q":
            break
        if ans == "s" or ans not in {"1", "2", "3", "4", "5"}:
            continue
        notes = input("notes (optional): ").strip()
        row["quality_human"] = {"score_1_5": float(ans), "reviewer": args.reviewer, "notes": notes or None}
        f.write_text(json.dumps(row, indent=2))
        print("saved.\n")
    print("Done. Re-run `python run.py report` to fold scores into the verdict.")


if __name__ == "__main__":
    main()
