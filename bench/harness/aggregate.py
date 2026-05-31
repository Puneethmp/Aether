"""Aggregate per-case result JSONs into per-component summaries.

Pure functions over the result dicts the runner wrote. Feeds report + decision.
"""

from __future__ import annotations

import statistics as st
from typing import Any


def _pct(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    k = max(0, min(len(s) - 1, int(round((p / 100.0) * (len(s) - 1)))))
    return round(s[k], 3)


def summarize_video(results: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(results)
    succ = [r for r in results if r.get("status") == "success"]
    auto_ok = [r for r in succ if r.get("quality_auto", {}).get("auto_pass")]
    runtimes = [r["runtime_s"] for r in succ if r.get("runtime_s")]
    costs = [r["cost_usd"] for r in succ if r.get("cost_usd")]
    vram = [r.get("gpu", {}).get("vram_peak_mb", 0.0) for r in succ]
    human = [
        r["quality_human"]["score_1_5"]
        for r in results
        if r.get("quality_human", {}).get("score_1_5") is not None
    ]
    by_cat: dict[str, dict[str, int]] = {}
    for r in results:
        c = r.get("category", "?")
        d = by_cat.setdefault(c, {"n": 0, "success": 0, "auto_pass": 0})
        d["n"] += 1
        if r.get("status") == "success":
            d["success"] += 1
        if r.get("quality_auto", {}).get("auto_pass"):
            d["auto_pass"] += 1
    mean_rt = round(st.mean(runtimes), 2) if runtimes else 0.0
    return {
        "n": n,
        "success": len(succ),
        "success_rate": round(len(succ) / n, 3) if n else 0.0,
        "failure_rate": round(1 - len(succ) / n, 3) if n else 0.0,
        "auto_pass": len(auto_ok),
        "auto_pass_rate": round(len(auto_ok) / n, 3) if n else 0.0,
        "runtime_s_mean": mean_rt,
        "runtime_s_p50": _pct(runtimes, 50),
        "runtime_s_p90": _pct(runtimes, 90),
        "cost_usd_mean": round(st.mean(costs), 4) if costs else 0.0,
        "cost_usd_total": round(sum(costs), 4),
        "vram_peak_mb": round(max(vram), 1) if vram else 0.0,
        "human_score_mean": round(st.mean(human), 2) if human else None,
        "human_reviewed": len(human),
        "throughput_per_hr": round(3600 / mean_rt, 1) if mean_rt else 0.0,
        "by_category": by_cat,
    }


def summarize_audio(results: list[dict[str, Any]]) -> dict[str, Any]:
    by_engine: dict[str, dict[str, Any]] = {}
    for r in results:
        eng = r.get("engine", "?")
        by_engine.setdefault(eng, {"_rows": []})["_rows"].append(r)
    out: dict[str, Any] = {}
    for eng, d in by_engine.items():
        rows = d["_rows"]
        succ = [r for r in rows if r.get("status") == "success"]
        rtf = [r["rtf"] for r in succ if r.get("rtf")]
        auto = [r for r in succ if r.get("quality_auto", {}).get("auto_pass")]
        human = [
            r["quality_human"]["score_1_5"]
            for r in rows
            if r.get("quality_human", {}).get("score_1_5") is not None
        ]
        long_ok = [
            r for r in succ if r.get("long_form") and r.get("quality_auto", {}).get("auto_pass")
        ]
        long_total = [r for r in succ if r.get("long_form")]
        out[eng] = {
            "n": len(rows),
            "success_rate": round(len(succ) / len(rows), 3) if rows else 0.0,
            "rtf_mean": round(st.mean(rtf), 4) if rtf else 0.0,
            "rtf_p90": _pct(rtf, 90),
            "auto_pass_rate": round(len(auto) / len(rows), 3) if rows else 0.0,
            "human_score_mean": round(st.mean(human), 2) if human else None,
            "cost_usd_total": round(sum(r.get("cost_usd", 0.0) for r in rows), 4),
            "long_form_stable": (len(long_ok) == len(long_total)) if long_total else None,
        }
    return out


def summarize_reliability(report: dict[str, Any]) -> dict[str, Any]:
    return report  # the reliability benchmark already emits an aggregate
