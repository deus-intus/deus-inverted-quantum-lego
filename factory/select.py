"""Nightly batch selection using the existing classical Ising QUBO solver."""

from __future__ import annotations

from typing import Dict, List, Sequence

from deus_inverted_quantum_lego import TerritoryCandidate, solve_ising_qubo_portfolio
from factory.constants import K_SELECT


def ticket_score(ticket: Dict[str, object]) -> float:
    admission = ticket.get("admission") if isinstance(ticket.get("admission"), dict) else {}
    value = float(admission.get("value") or 0.0)
    risk = float(admission.get("risk") or 0.0)
    return value - (0.5 * risk)


def select_batch(
    admitted: Sequence[Dict[str, object]],
    k_select: int = K_SELECT,
) -> Dict[str, object]:
    if len(admitted) < k_select:
        raise ValueError("not enough admitted tickets for the requested batch size")
    candidates: List[TerritoryCandidate] = []
    by_id = {}
    for ticket in admitted:
        ticket_id = str(ticket["ticket_id"])
        admission = ticket.get("admission") if isinstance(ticket.get("admission"), dict) else {}
        group = str(admission.get("group") or ticket_id)
        candidates.append(TerritoryCandidate(ticket_id, group, ticket_score(ticket)))
        by_id[ticket_id] = ticket
    solved = solve_ising_qubo_portfolio(candidates, k_select=k_select, replicas=6, steps=1200)
    selected_ids = [str(item["name"]) for item in solved["selected"]]
    return {
        "k_select": k_select,
        "solver": solved,
        "selected": [by_id[ticket_id] for ticket_id in selected_ids],
        "selected_ids": selected_ids,
    }
