"""Render aggregated metrics + decisions into a Markdown report + JSON."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any


def write_report(
    out_dir: Path,
    config_hash: str,
    gpu_tier: str,
    gpu_rate: float,
    sections: dict[str, dict[str, Any]],
    decisions: list[dict[str, Any]],
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "report.json").write_text(
        json.dumps({"sections": sections, "decisions": decisions}, indent=2)
    )
    md = _markdown(config_hash, gpu_tier, gpu_rate, sections, decisions)
    path = out_dir / "report.md"
    path.write_text(md)
    return path


def _verdict_badge(v: str) -> str:
    return {"GO": "✅ GO", "CONDITIONAL GO": "⚠️ CONDITIONAL GO", "NO-GO": "❌ NO-GO"}.get(v, v)


def _markdown(
    config_hash: str, gpu_tier: str, gpu_rate: float,
    sections: dict[str, Any], decisions: list[dict[str, Any]],
) -> str:
    L = [
        "# Aether GPU Validation — Benchmark Report",
        "",
        f"- Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- Config hash: `{config_hash}`  ·  GPU tier: **{gpu_tier}** (${gpu_rate:.2f}/hr)",
        "",
        "## Final verdicts",
        "",
        "| Component | Verdict | Failed critical | Failed warn |",
        "|---|---|---|---|",
    ]
    for d in decisions:
        L.append(
            f"| {d['component']} | {_verdict_badge(d['verdict'])} | "
            f"{', '.join(d['failed_critical']) or '—'} | {', '.join(d['failed_warn']) or '—'} |"
        )
    L.append("")
    for name, data in sections.items():
        L.append(f"## {name}")
        L.append("")
        L.append("```json")
        L.append(json.dumps(data, indent=2))
        L.append("```")
        L.append("")
    L.append("## Decision detail")
    for d in decisions:
        L.append("")
        L.append(f"### {d['component']} → {_verdict_badge(d['verdict'])}")
        L.append("")
        L.append("| Metric | Rule | Actual | Severity | Pass |")
        L.append("|---|---|---|---|---|")
        for c in d["checks"]:
            L.append(
                f"| {c['metric']} | {c['op']} {c['threshold']} | {c['actual']} | "
                f"{c['severity']} | {'✅' if c['passed'] else '❌'} |"
            )
    L.append("")
    L.append("> Verdicts are computed from measured metrics vs config/thresholds.yaml. "
             "Re-run with more cases or human review to firm up CONDITIONAL results.")
    return "\n".join(L)
