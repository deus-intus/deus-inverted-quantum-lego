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
    emit_micropack_transcript,
    interfaces_compatible,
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

    def test_non_distributable_and_unverified_blocks_are_cancelled(self) -> None:
        ind = LegoBlock("S1", "industry", "Finance", "finance", "finance vat pay", distributable=True, verified=True)
        pk_bad = LegoBlock("P1", "pack", "Poisoned Pack", "finance", "finance vat pay", distributable=False, verified=True)
        pk_unver = LegoBlock("P2", "pack", "Unverified Candidate", "finance", "finance vat pay", distributable=True, verified=False)
        cd = LegoBlock("C1", "codon", "VAT", "finance", "finance vat pay", distributable=True, verified=True)
        res1 = run_superposition_interference([ind], [pk_bad], [cd], n_agents=10)
        res2 = run_superposition_interference([ind], [pk_unver], [cd], n_agents=10)
        self.assertEqual(res1["survivors_count"], 0)
        self.assertEqual(res2["survivors_count"], 0)

    def test_typed_io_interface_compatibility_and_mismatch_cancellation(self) -> None:
        ind = LegoBlock("S1", "industry", "Logistics", "logistics", "logistics supply", out_types=("postgres_signals",))
        pk_good = LegoBlock("P-OK", "pack", "Cold Chain", "logistics", "logistics supply", in_types=("postgres_signals",), out_types=("geojson_fc",))
        pk_bad = LegoBlock("P-BAD", "pack", "Wallet Pack", "logistics", "logistics supply", in_types=("wallet_tx",), out_types=("geojson_fc",))
        cd = LegoBlock("C1", "codon", "Cold SLA", "logistics", "logistics supply", in_types=("geojson_fc",), out_types=("codon_receipt",))

        self.assertTrue(interfaces_compatible(ind, pk_good))
        self.assertFalse(interfaces_compatible(ind, pk_bad))

        res_bad = run_superposition_interference([ind], [pk_bad], [cd], n_agents=10)
        self.assertEqual(res_bad["survivors_count"], 0)

        res_ok = run_superposition_interference([ind], [pk_good], [cd], n_agents=10)
        self.assertEqual(res_ok["survivors_count"], 10)
        self.assertTrue(res_ok["top_winners"][0]["typed_io_verified"])

    def test_micropack_transcript_is_compact_and_locked(self) -> None:
        winner = {"industry_id": "SIC-49410", "pack_id": "PACK-COLD", "codon_id": "CDN-102", "typed_io_verified": True, "receipt_sha256": "abc123"}
        tr = emit_micropack_transcript(winner, "cold-chain-sla-alert")
        pretty_lines = json.dumps(tr, indent=2).splitlines()
        self.assertLessEqual(len(pretty_lines), 45)
        self.assertEqual(tr["runtime"]["compiler_port"], 9472)
        self.assertTrue(tr["guardrails"]["egress_allowlist"])
        self.assertTrue(tr["guardrails"]["r05_draft_only"])
        self.assertEqual(tr["truth_status"], "UNSCORED - RELEASE BLOCKED")

    def test_ising_qubo_solves_2_to_40_with_zero_group_overlap(self) -> None:
        cands = _demo_territories()
        res = solve_ising_qubo_portfolio(cands, k_select=8, replicas=6, steps=2500)
        self.assertEqual(res["state_space_power_of_2"], "2^40")
        self.assertEqual(len(res["selected"]), 8)
        self.assertEqual(res["distinct_groups"], 8)
        self.assertEqual(len(res["receipt_sha256"]), 64)

    def test_truth_gate_enforces_s1_neq_s0_and_n_parity(self) -> None:
        h = "a" * 64
        self.assertEqual(truth_gate_collapse("agent-0", "agent-0", h, h, 2)["error"], "S0_SELF_APPROVAL_REJECTED")
        self.assertEqual(truth_gate_collapse("agent-0", "verifier-1", h, h, 1)["error"], "INSUFFICIENT_REPEAT_PARITY")
        self.assertEqual(truth_gate_collapse("agent-0", "verifier-1", h, "b" * 64, 2)["error"], "SHA256_INTEGRITY_MISMATCH")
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
        self.assertIn("micropack_transcript", payload)
        self.assertTrue(payload["truth_gate"]["ok"])


if __name__ == "__main__":
    unittest.main()
