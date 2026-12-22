"""Unit tests for Deus Inverted Quantum Lego Engine (zero external dependencies)."""

from __future__ import annotations

import io
import json
import unittest
from contextlib import redirect_stdout

from deus_inverted_quantum_lego import (
    LegoBlock,
    TerritoryCandidate,
    _score,
    domain_bitmask,
    gene_masks_from_vectors,
    gene_strengths_from_vectors,
    run_strength_interference,
    _strength,
    run_full_interference,
    solve_grouped_qubo_exact,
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
    def test_full_interference_matches_one_by_one_brute_force(self) -> None:
        inds, pks, cdns = _demo_blocks()
        res = run_full_interference(inds, pks, cdns, top_k=5)
        brute = [r for i in inds for p in pks for c in cdns if (r := _score(i, p, c)) is not None]
        self.assertEqual(res["combinations_total"], len(inds) * len(pks) * len(cdns))
        self.assertEqual(res["combinations_checked"], res["combinations_total"])
        self.assertEqual(res["survivors_count"], len(brute))
        self.assertEqual(res["top_winners"][0]["amplitude"], max(a for a, _ in brute))
        self.assertEqual(len(res["top_winners"]), 5)
        amps = [w["amplitude"] for w in res["top_winners"]]
        self.assertEqual(amps, sorted(amps, reverse=True))

    def test_old_name_now_checks_every_combination(self) -> None:
        inds, pks, cdns = _demo_blocks()
        old = run_superposition_interference(inds, pks, cdns, n_agents=12_000, top_k=3)
        new = run_full_interference(inds, pks, cdns, top_k=3)
        self.assertEqual(old["survivors_count"], new["survivors_count"])
        self.assertEqual(old["top_winners"], new["top_winners"])

    def test_keywords_match_word_starts_only(self) -> None:
        vat = 1 << 1  # "vat" is index 1 in DEFAULT_DOMAINS
        self.assertFalse(domain_bitmask("Private security activities") & vat)
        self.assertTrue(domain_bitmask("VAT returns") & vat)
        self.assertTrue(domain_bitmask("construction of roads") & (1 << 15))  # stem "construct"

    def test_gene_masks_from_vectors_assign_every_block(self) -> None:
        genes = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
        blocks = {"a": [0.9, 0.1, 0.0], "b": [0.0, 0.2, 0.9], "c": [0.0, 0.0, 0.0]}
        masks = gene_masks_from_vectors(blocks, genes, max_genes=1)
        self.assertEqual(masks["a"], 0b001)
        self.assertEqual(masks["b"], 0b100)
        self.assertNotEqual(masks["c"], 0)
        blk = LegoBlock("X", "pack", "no keywords here", "", "", gene_mask=0b101)
        self.assertEqual(blk.mask, 0b101)

    def _strength_blocks(self):
        import random as _r
        rng = _r.Random(7)
        genes = [[rng.random() for _ in range(6)] for _ in range(6)]
        vecs = {f"{k}{n}": [rng.random() for _ in range(6)] for k, cnt in (("i", 9), ("p", 11), ("c", 7)) for n in range(cnt)}
        st = gene_strengths_from_vectors(vecs, genes)
        mk = lambda k, n, **kw: LegoBlock(f"{k}{n}", k, "", "", "", genes=st[f"{k}{n}"], **kw)
        inds = [mk("i", n) for n in range(9)]
        pks = [mk("p", n, distributable=(n != 3)) for n in range(11)]
        cds = [mk("c", n) for n in range(7)]
        return inds, pks, cds

    def test_strength_scoring_matches_brute_force_both_engines(self) -> None:
        inds, pks, cds = self._strength_blocks()
        brute = sorted(
            ((sc, i.block_id, p.block_id, c.block_id) for i in inds for p in pks for c in cds
             if (sc := _strength(i, p, c, 2.0)) is not None),
            key=lambda t: -t[0],
        )
        try:
            import numpy  # noqa: F401
            engines = (False, True)
        except ImportError:
            engines = (False,)  # zero-dependency install: check the pure-Python engine only
        for use_np in engines:
            res = run_strength_interference(inds, pks, cds, top_k=8, use_numpy=use_np)
            self.assertEqual(res["combinations_checked"], 9 * 11 * 7)
            self.assertEqual(res["gated_out_count"], 9 * 7)  # one non-distributable pack
            got = [(w["industry_id"], w["pack_id"], w["codon_id"]) for w in res["top_winners"]]
            self.assertEqual(got, [b[1:] for b in brute[:8]])
            self.assertAlmostEqual(res["top_winners"][0]["score"], brute[0][0], places=6)

    def test_gene_strengths_downweight_magnet_genes(self) -> None:
        genes = [[1.0, 0.0], [0.0, 1.0]]
        # gene 0 matches every block about equally (a magnet); gene 1 separates them
        vecs = {"a": [1.0, 0.9], "b": [1.0, 0.1], "c": [1.0, 0.5]}
        st = gene_strengths_from_vectors(vecs, genes)
        self.assertGreater(st["a"][1], st["b"][1])
        self.assertAlmostEqual(sum(v * v for v in st["a"]), 1.0, places=9)

    def test_grouped_qubo_exact_equals_brute_force(self) -> None:
        cands = _demo_territories()[:14]
        res = solve_grouped_qubo_exact(cands, k_select=4)
        best_k = solve_ising_qubo_portfolio(cands, k_select=4)
        # brute force all 2^14 selections with the same energy
        mx = max(c.score for c in cands)
        def energy(bits: int) -> float:
            sel = [i for i in range(len(cands)) if bits >> i & 1]
            e = 3.5 * (len(sel) - 4) ** 2 - sum(cands[i].score / mx for i in sel)
            e += 0.95 * sum(1 for x in range(len(sel)) for y in range(x + 1, len(sel)) if cands[sel[x]].group == cands[sel[y]].group)
            return e
        exact = min(energy(b) for b in range(1 << len(cands)))
        self.assertAlmostEqual(res["ground_energy"], round(exact, 4), places=4)
        self.assertGreaterEqual(best_k["ground_energy"], res["ground_energy"] - 1e-9)

    def test_non_distributable_and_unverified_blocks_are_cancelled(self) -> None:
        ind = LegoBlock("S1", "industry", "Finance", "finance", "finance vat pay", distributable=True, verified=True)
        pk_bad = LegoBlock("P1", "pack", "Poisoned Pack", "finance", "finance vat pay", distributable=False, verified=True)
        pk_unver = LegoBlock("P2", "pack", "Unverified Candidate", "finance", "finance vat pay", distributable=True, verified=False)
        cd = LegoBlock("C1", "codon", "VAT", "finance", "finance vat pay", distributable=True, verified=True)
        res1 = run_full_interference([ind], [pk_bad], [cd])
        res2 = run_full_interference([ind], [pk_unver], [cd])
        self.assertEqual(res1["survivors_count"], 0)
        self.assertEqual(res2["survivors_count"], 0)

    def test_typed_io_interface_compatibility_and_mismatch_cancellation(self) -> None:
        ind = LegoBlock("S1", "industry", "Logistics", "logistics", "logistics supply", out_types=("postgres_signals",))
        pk_good = LegoBlock("P-OK", "pack", "Cold Chain", "logistics", "logistics supply", in_types=("postgres_signals",), out_types=("geojson_fc",))
        pk_bad = LegoBlock("P-BAD", "pack", "Wallet Pack", "logistics", "logistics supply", in_types=("wallet_tx",), out_types=("geojson_fc",))
        cd = LegoBlock("C1", "codon", "Cold SLA", "logistics", "logistics supply", in_types=("geojson_fc",), out_types=("codon_receipt",))

        self.assertTrue(interfaces_compatible(ind, pk_good))
        self.assertFalse(interfaces_compatible(ind, pk_bad))

        res_bad = run_full_interference([ind], [pk_bad], [cd])
        self.assertEqual(res_bad["survivors_count"], 0)

        res_ok = run_full_interference([ind], [pk_good], [cd])
        self.assertEqual(res_ok["survivors_count"], 1)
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

    def test_ising_qubo_2_to_40_reaches_exact_optimum_with_zero_group_overlap(self) -> None:
        cands = _demo_territories()
        res = solve_ising_qubo_portfolio(cands, k_select=8, replicas=6, steps=2500)
        exact = solve_grouped_qubo_exact(cands, k_select=8)
        self.assertAlmostEqual(res["ground_energy"], exact["ground_energy"], places=4)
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
        self.assertEqual(payload["superposition"]["combinations_checked"], payload["superposition"]["combinations_total"])
        self.assertTrue(payload["qubo"]["annealer_check"]["matches_exact"])
        self.assertIn("demo_note", payload["truth_gate"])
        self.assertEqual(len(payload["qubo"]["selected"]), 6)
        self.assertIn("micropack_transcript", payload)
        self.assertTrue(payload["truth_gate"]["ok"])


if __name__ == "__main__":
    unittest.main()
