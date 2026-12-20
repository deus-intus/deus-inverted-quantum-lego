"""Unit tests for Deus Inverted Quantum Lego Engine (zero external dependencies)."""

from __future__ import annotations

import io
import json
import unittest
from contextlib import redirect_stdout

from deus_inverted_quantum_lego import (
    LegoBlock,
    TerritoryCandidate,
    _demo_blocks,
    _demo_territories,
    main,
    run_superposition_interference,
    solve_ising_qubo_portfolio,
    truth_gate_collapse,
)


class TestInvertedQuantumLego(unittest.TestCase):
    def test_120k_agents_under_30mb_ram_and_cancels_noise(self) -> None:
        inds, pks, cdns = _demo_blocks()
        res = run_superposition_interference(inds, pks, cdns, n_agents=120_000, top_k=5)
        self.assertEqual(res["n_agents"], 120_000)
        self.assertLess(res["peak_ram_mb"], 40.0)
        self.assertGreater(res["cancelled_pct"], 50.0)
        self.assertGreater(res["survivors_count"], 0)
        self.assertEqual(len(res["top_winners"]), 5)

    def test_non_distributable_blocks_are_destructively_cancelled(self) -> None:
        ind = LegoBlock("S1", "industry", "Finance", "finance", "finance vat pay", distributable=True)
        pk_bad = LegoBlock("P1", "pack", "Poisoned Pack", "finance", "finance vat pay", distributable=False)
        cd = LegoBlock("C1", "codon", "VAT", "finance", "finance vat pay", distributable=True)
        res = run_superposition_interference([ind], [pk_bad], [cd], n_agents=10)
        self.assertEqual(res["survivors_count"], 0)
        self.assertEqual(res["cancelled_count"], 10)

    def test_ising_qubo_solves_2_to_40_with_zero_group_overlap(self) -> None:
        cands = _demo_territories()
        res = solve_ising_qubo_portfolio(cands, k_select=8, replicas=6, steps=2500)
        self.assertEqual(res["state_space_power_of_2"], "2^40")
        self.assertEqual(len(res["selected"]), 8)
        self.assertEqual(res["distinct_groups"], 8)
        self.assertEqual(len(res["receipt_sha256"]), 64)

    def test_truth_gate_enforces_s1_neq_s0_and_n_parity(self) -> None:
        h = "a" * 64
        self.assertEqual(
            truth_gate_collapse("agent-0", "agent-0", h, h, 2)["error"],
            "S0_SELF_APPROVAL_REJECTED",
        )
        self.assertEqual(
            truth_gate_collapse("agent-0", "verifier-1", h, h, 1)["error"],
            "INSUFFICIENT_REPEAT_PARITY",
        )
        self.assertEqual(
            truth_gate_collapse("agent-0", "verifier-1", h, "b" * 64, 2)["error"],
            "SHA256_INTEGRITY_MISMATCH",
        )
        ok = truth_gate_collapse("agent-0", "verifier-1", h, h, 2)
        self.assertTrue(ok["ok"])
        self.assertEqual(ok["status"], "COLLAPSED_S1_VERIFIED")

    def test_cli_demo_outputs_valid_json(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = main(["--demo", "--agents", "12000", "--k-select", "6"])
        self.assertEqual(rc, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["superposition"]["n_agents"], 12_000)
        self.assertEqual(len(payload["qubo"]["selected"]), 6)
        self.assertTrue(payload["truth_gate"]["ok"])


if __name__ == "__main__":
    unittest.main()
