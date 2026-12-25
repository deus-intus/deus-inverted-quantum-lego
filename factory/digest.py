"""Morning digest for one sandbox night."""

from __future__ import annotations

from typing import Dict, List

from factory.constants import TRUTH_SCORE

NOT_CONNECTED = (
    "real :9472 compiler",
    "real nanobot worker path",
    "real connective-estate vault",
    "real Mac Studio / Drive vault copies",
    "real knowledge.db index",
    "real blind verifier plane (mac-mini:11435)",
    "inference plane :20128 / :8010 / :8000",
    "Tailscale hosts, n8n, Teemill, Stripe",
)


def render_digest(report: Dict[str, object]) -> str:
    lines: List[str] = [
        "# Morning digest — sandbox overnight factory",
        "",
        "Classical QUBO/Ising selector. No physical qubits. Offline sandbox only.",
        "",
        f"- tickets queued: {report['tickets_queued']}",
        f"- tickets rejected: {report['tickets_rejected']}",
        f"- tickets admitted: {report['tickets_admitted']}",
        f"- tickets selected: {report['tickets_selected']}",
        f"- tickets passed: {report['tickets_passed']}",
        f"- tickets failed: {report['tickets_failed']}",
        f"- tickets not selected: {report['tickets_not_selected']}",
        f"- runtime_ms: {report['runtime_ms']}",
        "",
        "## Rejected tickets",
        "",
    ]
    rejected = list(report.get("rejected") or [])
    if not rejected:
        lines.append("- none")
    for item in rejected:
        lines.append(f"- {item['ticket_id']}: {item['reason']}")

    lines.extend(["", "## Selected tickets", ""])
    for item in report.get("selected") or []:
        lines.append(
            f"- {item['ticket_id']}: verdict {item['verdict']}; "
            f"S0={item['s0']}; S1={item['s1']}; N={item['n_runs']}; "
            f"changed={', '.join(item['changed_files']) or 'none'}"
        )
        summary = str(item.get("diff_summary") or "").strip()
        if summary:
            lines.append(f"  diff: {summary}")

    lines.extend(["", "## Not selected", ""])
    not_selected = list(report.get("not_selected_ids") or [])
    if not not_selected:
        lines.append("- none")
    for ticket_id in not_selected:
        lines.append(f"- {ticket_id}")

    lines.extend(["", "## NOT CONNECTED", ""])
    for item in NOT_CONNECTED:
        lines.append(f"- {item}")

    lines.extend(["", TRUTH_SCORE, ""])
    return "\n".join(lines)
