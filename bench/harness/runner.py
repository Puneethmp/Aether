"""Resumable, fault-isolated test runner.

- Each case writes results/metrics/<component>/<case_id>.json.
- Re-running skips completed cases (resume) unless --force.
- Every case is wrapped: an exception becomes a recorded 'error' result, never a
  crash — so one bad generation can't abort a multi-hour run.
"""

from __future__ import annotations

import json
import logging
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any

log = logging.getLogger("bench.runner")


def run_cases(
    component: str,
    cases: Iterable[dict[str, Any]],
    execute: Callable[[dict[str, Any]], Any],
    results_dir: Path,
    case_id_key: str = "case_id",
    force: bool = False,
) -> list[Any]:
    out_dir = results_dir / component
    out_dir.mkdir(parents=True, exist_ok=True)
    results: list[Any] = []
    cases = list(cases)
    for i, case in enumerate(cases, 1):
        cid = case[case_id_key]
        path = out_dir / f"{cid}.json"
        if path.exists() and not force:
            log.info("[%s] %d/%d skip (done): %s", component, i, len(cases), cid)
            results.append(json.loads(path.read_text()))
            continue
        log.info("[%s] %d/%d run: %s", component, i, len(cases), cid)
        try:
            result = execute(case)
        except Exception as e:  # fault isolation — record, never crash the run
            log.exception("[%s] case %s errored", component, cid)
            result = {
                "case_id": cid,
                "component": component,
                "status": "error",
                "failure_reason": f"{type(e).__name__}: {e}",
            }
        from harness.metrics import write_result

        write_result(path, result)
        results.append(_as_dict(result))
    return results


def _as_dict(obj: Any) -> Any:
    if hasattr(obj, "__dataclass_fields__"):
        from harness.metrics import _clean

        return _clean(obj)
    return obj
