# Deus Inverted Quantum Lego Engine (`deus-inverted-quantum-lego`)

> **Zero-dependency Python reference implementation of Inverted Quantum Pick-and-Mix Computing:** score **every** combination of your building blocks, find the **proven best** portfolio selection, and gate results through an external `S1 > S0` check, running locally on hardware you own.

### Honest Calibration
This is classical software. It does **not** use physical qubits. It borrows the *structure* of quantum algorithms (superposition, interference, Ising/QUBO energy, measurement collapse) and runs it as deterministic Python. We deliberately publish no speed or memory figures: run it on your own machine and see the numbers for yourself.

---

## Run It Yourself (no `pip install`)

```bash
git clone https://github.com/deus-intus/deus-inverted-quantum-lego.git
cd deus-inverted-quantum-lego
python3 deus_inverted_quantum_lego.py --demo --k-select 8
python3 -m unittest discover -s tests -v
```

The demo prints how many combinations exist, how many were checked (all of them), how many survived, the best-scoring ones, the exact best portfolio, and whether the annealer reached the same answer. The tests re-check the engine against plain one-by-one brute force.

---

## How It Works

1. **Full-coverage interference (no sampling):** every industry × pack × codon combination is scored. Blocks with identical signatures always score the same, so each group of identical combinations is scored once and counted by size. Counts and rankings are exactly what checking every triple one by one would give, and the tests prove it.
2. **Matching you can trust:** keywords match whole word starts only (`vat` matches "VAT", never "private"). Or skip keywords entirely: `gene_masks_from_vectors` assigns each block to its closest categories by meaning, using embeddings from any model you choose, so no block is dropped because its wording missed a list.
3. **Strength scoring:** `gene_strengths_from_vectors` gives each block a graded profile across your categories, standardised so a category that matches everything stops dominating. `run_strength_interference` then scores every combination by how strongly the three blocks share the same categories, and returns the exact best ones. Scores are continuous, so rankings separate instead of tying. It uses numpy if installed (same answers, faster) and plain Python otherwise.
4. **Exact grouped QUBO portfolio solver:** `solve_grouped_qubo_exact` finds the proven minimum-energy selection over all `2^N` choices when repulsion applies within groups (for example "no two districts in the same county"). It works group by group instead of enumerating every selection. For energies without that structure, `solve_ising_qubo_portfolio` (simulated annealing) remains available, and the demo checks it against the exact answer.
5. **External `S1 > S0` gate:** `truth_gate_collapse` refuses self-approval (`verifier_id == builder_id`), single runs (`N < 2`), and hash mismatches. In the demo it is a **format check only**: the demo supplies both ids and the same hash, so it always passes. Real verification needs an independent party computing `observed_sha256` itself.

---

## Part of the Deus Intus Open-Source Sovereign Engineering Suite (MIT)

- [`deus-inverted-quantum-lego`](https://github.com/deus-intus/deus-inverted-quantum-lego) — Full-coverage Lego interference, exact grouped QUBO & `S1 > S0` gate.
- [`deus-bounded-godel-gate`](https://github.com/deus-intus/deus-bounded-godel-gate) — External Tarski Truth Gate (`S1 > S0`) for evolving AI workflows.
- [`deus-cyber-essentials-uk-auditor`](https://github.com/deus-intus/deus-cyber-essentials-uk-auditor) — Read-only UK Cyber Essentials local host checker.
- [`deus-minimum-representation-compressor`](https://github.com/deus-intus/deus-minimum-representation-compressor) — Structured context compressor with SHA-256 receipts.
- [`deus-vectormesh`](https://github.com/deus-intus/deus-vectormesh) — Zero-dependency pure-Python local vector store.

---

## Support Independent Sovereign Software

If this is useful to your team, you can **[Buy Me a Drink (Stripe)](https://donate.stripe.com/eVqcN4a7L2UEfQSe6ceME0o)** — or explore owned UK Sovereign AI systems at **[deusintus.co.uk](https://deusintus.co.uk)**.

*Awaken the Power Within — Deus Intus Ltd (London, UK) · MIT Licence*
