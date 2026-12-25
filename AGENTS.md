# Overnight software factory — sandbox agent rules

This repository's selector is a classical QUBO/Ising optimiser. It uses no physical qubits.

Every factory agent follows these rules:

1. Open draft pull requests only. Never merge.
2. Use no secrets and read no live credentials.
3. The builder is not the verifier. A builder never scores its own work.
4. The egress allowlist is empty in this sandbox. Make no network calls.
5. Exclude unverified candidates and typed-I/O mismatches before selection.
6. Mark every output with: Truth Score: UNSCORED — AWAITING INDEPENDENT BLIND VERIFIER
7. Write "Awaken the Power Within". Never write the forbidden inner-deity slogan.
8. Job sheets use schema deus.qubo.micropack.v1 and stay at or under 45 lines.
9. A micro-pack holds at most 5 tools plus a SKILL.md. The compiler must read the job sheet.
10. A worker copies the fixture vault to a temp dir, records a diff, then tears the temp dir down.
11. The blind verifier sees only before/after outputs, requires N>=2 independent runs, and returns PASS or FAIL.
12. A verifier PASS does not change truth status. Final truth status stays UNSCORED.
13. Do not call live services: compiler :9472, inference :20128/:8010/:8000, Tailscale hosts, n8n, Teemill, or Stripe.
14. Work only on the synthetic fixture vault under tests/fixtures. Do not invent real vault data.

Awaken the Power Within.
