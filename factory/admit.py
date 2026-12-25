"""Admit verified, typed, offline tickets. Reject unsafe or mismatched sheets."""

from __future__ import annotations

import json
from typing import Dict, List, Sequence, Tuple

from factory.constants import (
    ALLOWED_ACTIONS,
    ALLOWED_TOOLS,
    LIVE_MARKERS,
    MAX_JOB_SHEET_LINES,
    MAX_TOOLS,
    SCHEMA,
    VAULT_IO,
)


def pretty_line_count(payload: Dict[str, object]) -> int:
    public = {k: v for k, v in payload.items() if not str(k).startswith("_")}
    return len(json.dumps(public, indent=2).splitlines())


def _types(admission: Dict[str, object], key: str) -> List[str]:
    raw = admission.get(key) or []
    if not isinstance(raw, list):
        return []
    return [str(item).strip().lower() for item in raw]


def reject_reason(ticket: Dict[str, object]) -> str:
    if ticket.get("schema") != SCHEMA:
        return "SCHEMA_MISMATCH"
    if pretty_line_count(ticket) > MAX_JOB_SHEET_LINES:
        return "JOB_SHEET_EXCEEDS_45_LINES"

    admission = ticket.get("admission") if isinstance(ticket.get("admission"), dict) else {}
    if admission.get("unsafe") is True:
        return "UNSAFE_TICKET"
    if admission.get("verified") is not True:
        return "UNVERIFIED_CANDIDATE"
    dna = ticket.get("dna_chain") if isinstance(ticket.get("dna_chain"), dict) else {}
    if dna.get("typed_io_verified") is not True:
        return "TYPED_IO_UNVERIFIED"
    if VAULT_IO not in _types(admission, "in_types") or VAULT_IO not in _types(admission, "out_types"):
        return "TYPED_IO_MISMATCH"
    action = str(admission.get("action") or "")
    if action not in ALLOWED_ACTIONS:
        return "ACTION_NOT_ALLOWED"

    runtime = ticket.get("runtime") if isinstance(ticket.get("runtime"), dict) else {}
    tools = list(runtime.get("scoped_tools") or [])
    if len(tools) > MAX_TOOLS or int(runtime.get("max_scoped_tools") or len(tools)) > MAX_TOOLS:
        return "MICRO_PACK_EXCEEDS_5_TOOLS"
    unknown = [name for name in tools if name not in ALLOWED_TOOLS]
    if unknown:
        return "TOOL_NOT_ON_SANDBOX_ALLOWLIST"

    guardrails = ticket.get("guardrails") if isinstance(ticket.get("guardrails"), dict) else {}
    egress = guardrails.get("egress_allowlist")
    if egress not in ([], None, False):
        return "EGRESS_ALLOWLIST_NOT_EMPTY"

    blob = json.dumps({k: v for k, v in ticket.items() if not str(k).startswith("_")}).lower()
    if any(marker in blob for marker in LIVE_MARKERS):
        return "LIVE_SERVICE_REFERENCE"
    if runtime.get("compiler_port") in (9472, "9472"):
        return "LIVE_COMPILER_PORT"
    return ""


def admit_tickets(
    tickets: Sequence[Dict[str, object]],
) -> Tuple[List[Dict[str, object]], List[Dict[str, str]]]:
    admitted: List[Dict[str, object]] = []
    rejected: List[Dict[str, str]] = []
    for ticket in tickets:
        reason = reject_reason(ticket)
        ticket_id = str(ticket.get("ticket_id") or "")
        if reason:
            rejected.append({"ticket_id": ticket_id, "reason": reason})
        else:
            admitted.append(ticket)
    return admitted, rejected
