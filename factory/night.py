"""One offline sandbox night: admit, QUBO-select, compile, work, verify, digest."""

from __future__ import annotations

import tempfile
import time
from pathlib import Path
from typing import Dict, Optional

from factory.admit import admit_tickets
from factory.compiler import compile_micropack
from factory.constants import BUILDER_ID, K_SELECT, N_RUNS, VERIFIER_ID
from factory.digest import render_digest
from factory.queue import load_queue
from factory.select import select_batch
from factory.verifier import verify_blind
from factory.worker import run_micropack

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_QUEUE = ROOT / "factory" / "queue"
DEFAULT_VAULT = ROOT / "tests" / "fixtures" / "synthetic-vault"


def _diff_summary(diff: str) -> str:
    added = sum(1 for line in diff.splitlines() if line.startswith("+") and not line.startswith("+++"))
    removed = sum(1 for line in diff.splitlines() if line.startswith("-") and not line.startswith("---"))
    return f"+{added}/-{removed} lines"


def run_night(
    queue_dir: Optional[Path] = None,
    vault_dir: Optional[Path] = None,
    k_select: int = K_SELECT,
    n_runs: int = N_RUNS,
) -> Dict[str, object]:
    t0 = time.perf_counter()
    queue_dir = Path(queue_dir or DEFAULT_QUEUE)
    vault_dir = Path(vault_dir or DEFAULT_VAULT)
    tickets = load_queue(queue_dir)
    admitted, rejected = admit_tickets(tickets)
    batch = select_batch(admitted, k_select=k_select)
    selected = list(batch["selected"])
    selected_ids = list(batch["selected_ids"])
    admitted_ids = [str(t["ticket_id"]) for t in admitted]
    not_selected_ids = [tid for tid in admitted_ids if tid not in selected_ids]

    selected_rows = []
    passed = 0
    failed = 0
    with tempfile.TemporaryDirectory(prefix="factory-night-") as tmp:
        pack_root = Path(tmp) / "packs"
        pack_root.mkdir()
        for ticket in selected:
            pack = compile_micropack(ticket, pack_root)
            runs = []
            last_worker = None
            worker_error = ""
            for _ in range(n_runs):
                last_worker = run_micropack(pack, vault_dir)
                if last_worker.get("error") or not last_worker.get("torn_down"):
                    worker_error = str(last_worker.get("error") or "TEARDOWN_FAILED")
                    break
                runs.append({"before": last_worker["before"], "after": last_worker["after"]})
            if worker_error:
                verdict = {
                    "verdict": "FAIL",
                    "s0": None,
                    "s1": None,
                    "n_runs": len(runs),
                    "error": worker_error,
                    "truth_status": None,
                }
            else:
                verdict = verify_blind(runs, builder_id=BUILDER_ID, verifier_id=VERIFIER_ID)
            if verdict["verdict"] == "PASS":
                passed += 1
            else:
                failed += 1
            selected_rows.append(
                {
                    "ticket_id": ticket["ticket_id"],
                    "verdict": verdict["verdict"],
                    "s0": verdict.get("s0"),
                    "s1": verdict.get("s1"),
                    "n_runs": verdict.get("n_runs"),
                    "error": verdict.get("error") or "",
                    "changed_files": list((last_worker or {}).get("changed_files") or []),
                    "diff_summary": _diff_summary(str((last_worker or {}).get("diff") or "")),
                    "truth_status": verdict.get("truth_status"),
                }
            )

    runtime_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    report: Dict[str, object] = {
        "tickets_queued": len(tickets),
        "tickets_rejected": len(rejected),
        "tickets_admitted": len(admitted),
        "tickets_selected": len(selected),
        "tickets_passed": passed,
        "tickets_failed": failed,
        "tickets_not_selected": len(not_selected_ids),
        "runtime_ms": runtime_ms,
        "rejected": rejected,
        "rejected_ids": [item["ticket_id"] for item in rejected],
        "selected": selected_rows,
        "selected_ids": selected_ids,
        "not_selected_ids": not_selected_ids,
        "qubo": batch["solver"],
    }
    report["digest"] = render_digest(report)
    return report
