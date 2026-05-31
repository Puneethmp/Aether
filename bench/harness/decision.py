"""Decision framework: aggregated metrics + thresholds → GO / CONDITIONAL / NO-GO.

Rules live in config/thresholds.yaml. Each rule is (metric, op, value, severity).
- A failed CRITICAL rule → NO-GO.
- A failed WARN rule (or a missing human score) → CONDITIONAL GO.
- All pass → GO.
The output is deterministic and auditable: every rule's pass/fail is recorded.
"""

from __future__ import annotations

import operator
from typing import Any

_OPS = {
    "<": operator.lt, "<=": operator.le, ">": operator.gt,
    ">=": operator.ge, "==": operator.eq, "!=": operator.ne,
}


def _get(metrics: dict[str, Any], path: str) -> Any:
    cur: Any = metrics
    for part in path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return None
    return cur


def evaluate(component: str, metrics: dict[str, Any], rules: list[dict[str, Any]]) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    no_go = False
    conditional = False
    for rule in rules:
        actual = _get(metrics, rule["metric"])
        op = _OPS[rule["op"]]
        severity = rule.get("severity", "critical")
        if actual is None:
            passed = False
            note = "metric missing — not measured"
            conditional = True
        else:
            try:
                passed = bool(op(actual, rule["value"]))
            except TypeError:
                passed = False
                note = "type mismatch"
            else:
                note = ""
            if not passed:
                if severity == "critical":
                    no_go = True
                else:
                    conditional = True
        checks.append({
            "metric": rule["metric"],
            "op": rule["op"],
            "threshold": rule["value"],
            "actual": actual,
            "severity": severity,
            "passed": passed,
            "note": note,
            "desc": rule.get("desc", ""),
        })
    verdict = "NO-GO" if no_go else ("CONDITIONAL GO" if conditional else "GO")
    return {
        "component": component,
        "verdict": verdict,
        "checks": checks,
        "failed_critical": [c["metric"] for c in checks if not c["passed"] and c["severity"] == "critical"],
        "failed_warn": [c["metric"] for c in checks if not c["passed"] and c["severity"] != "critical"],
    }
