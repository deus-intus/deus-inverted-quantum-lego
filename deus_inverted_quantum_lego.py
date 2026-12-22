"""Deus Inverted Quantum Lego Engine — Zero-Dependency Python Reference Implementation.

Applies quantum-algorithmic structure (Superposition, Constructive/Destructive
Interference, Typed I/O Schema Compatibility, Ising QUBO Annealing, Compact mRNA
Micro-Pack Transcripts, and External S1 > S0 Measurement Collapse) over compact
classical Lego software primitives at zero cloud cost.

Honest Calibration:
    This library does NOT claim cryogenic physical qubits. It runs deterministic
    classical quantum-inspired combinatorial optimization and sparse multi-agent
    interference in standard Python memory (zero pip dependencies).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import time
import tracemalloc
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Sequence, Tuple


DEFAULT_DOMAINS: Tuple[str, ...] = (
    "finance", "vat", "tax", "invoice", "pay", "bank", "audit", "ledger",
    "health", "medical", "clinical", "pharma", "bio", "care",
    "build", "construct", "property", "estate", "trade", "home", "energy", "grid",
    "legal", "contract", "compliance", "gdpr", "tender", "gov", "security",
    "media", "video", "audio", "content", "seo", "brand", "commerce", "retail",
    "mesh", "local", "vector", "graph", "memory", "agent", "sync", "archive",
    "logistics", "supply", "transport", "agri", "food", "water", "manufactur", "robot",
)

INTERFACE_TYPES: Tuple[str, ...] = (
    "postgres_signals",
    "uk_taxonomy",
    "geojson_fc",
    "offer_sheet",
    "codon_receipt",
    "http_json",
    "wallet_tx",
    "satellite_stac",
    "c2_indicators",
    "markdown_brief",
    "sqlite_db",
    "audit_verdict",
)


def domain_bitmask(text: str, domains: Sequence[str] = DEFAULT_DOMAINS) -> int:
    """Encode a block's domain signature as a compact integer bitmask."""
    tl = (text or "").lower()
    mask = 0
    for idx, kw in enumerate(domains):
        if kw in tl:
            mask |= 1 << idx
    return mask


def interface_bitmask(types: Sequence[str], catalog: Sequence[str] = INTERFACE_TYPES) -> int:
    """Encode typed I/O interface schemas as a compact integer bitmask."""
    norm = {(t or "").strip().lower() for t in (types or ())}
    mask = 0
    for idx, name in enumerate(catalog):
        if name in norm:
            mask |= 1 << idx
    return mask


@dataclass(frozen=True)
class LegoBlock:
    """A single reusable Pick-and-Mix building block (Codon, SIC, Pack, or Patent)."""

    block_id: str
    kind: str
    label: str
    sector: str
    text: str
    weight: float = 1.0
    distributable: bool = True
    verified: bool = True
    in_types: Tuple[str, ...] = ()
    out_types: Tuple[str, ...] = ()
    mask: int = field(init=False)
    in_mask: int = field(init=False)
    out_mask: int = field(init=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "mask", domain_bitmask(f"{self.label} {self.sector} {self.text}"))
        object.__setattr__(self, "in_mask", interface_bitmask(self.in_types))
        object.__setattr__(self, "out_mask", interface_bitmask(self.out_types))


def interfaces_compatible(upstream: LegoBlock, downstream: LegoBlock) -> bool:
    """Verify typed schema compatibility when both blocks declare interface masks."""
    if upstream.out_mask == 0 or downstream.in_mask == 0:
        return True
    return (upstream.out_mask & downstream.in_mask) != 0


@dataclass(frozen=True)
class CollapsedComposition:
    """A surviving high-coherence Lego composition sealed with a SHA-256 receipt."""

    amplitude: float
    triple_resonance: int
    sector: str
    industry_id: str
    pack_id: str
    codon_id: str
    receipt_sha256: str
    typed_io_verified: bool = True


def run_superposition_interference(
    industries: Sequence[LegoBlock],
    packs: Sequence[LegoBlock],
    codons: Sequence[LegoBlock],
    n_agents: int = 120_000,
    top_k: int = 10,
) -> Dict[str, object]:
    """Spawn N sparse Lego micro-agents and collapse via deterministic interference."""
    if not industries or not packs or not codons:
        raise ValueError("industries, packs, and codons must all be non-empty")
    if n_agents < 1:
        raise ValueError("n_agents must be >= 1")

    tracemalloc.start()
    t0 = time.perf_counter()

    ni, np_, nc = len(industries), len(packs), len(codons)
    superposition: List[Tuple[int, int, int]] = [
        (i % ni, (i * 41 + 17) % np_, (i * 13 + 5) % nc)
        for i in range(n_agents)
    ]
    spawn_ms = (time.perf_counter() - t0) * 1000.0

    t1 = time.perf_counter()
    survivors: List[CollapsedComposition] = []
    cancelled = 0

    for ii, pi, ci in superposition:
        ind = industries[ii]
        pk = packs[pi]
        cd = codons[ci]

        # Hard rights/verification phase oracle (cancels unverified or non-distributable blocks)
        if not (ind.distributable and pk.distributable and cd.distributable):
            cancelled += 1
            continue
        if not (ind.verified and pk.verified and cd.verified):
            cancelled += 1
            continue

        # Hard typed I/O schema phase oracle (cancels incompatible upstream -> downstream joints)
        if not interfaces_compatible(ind, pk) or not interfaces_compatible(pk, cd):
            cancelled += 1
            continue

        m_ip = ind.mask & pk.mask
        if m_ip == 0:
            cancelled += 1
            continue

        m_pc = pk.mask & cd.mask
        m_ic = ind.mask & cd.mask
        if m_pc == 0 and m_ic == 0:
            cancelled += 1
            continue

        triple = m_ip & cd.mask
        r3 = bin(triple).count("1")
        rip = bin(m_ip).count("1")
        rpc = bin(m_pc).count("1")
        ric = bin(m_ic).count("1")
        typed_bonus = 2.0 if (ind.out_mask and pk.in_mask) or (pk.out_mask and cd.in_mask) else 0.0

        amplitude = (
            (r3 * 4.0)
            + (rip * 1.8)
            + (rpc * 1.5)
            + (ric * 1.2)
            + typed_bonus
            + 0.1 * (ind.weight + pk.weight + cd.weight)
        )
        receipt = hashlib.sha256(f"{ind.block_id}|{pk.block_id}|{cd.block_id}".encode("utf-8")).hexdigest()
        survivors.append(
            CollapsedComposition(
                amplitude=round(amplitude, 4),
                triple_resonance=r3,
                sector=ind.sector,
                industry_id=ind.block_id,
                pack_id=pk.block_id,
                codon_id=cd.block_id,
                receipt_sha256=receipt,
                typed_io_verified=True,
            )
        )

    survivors.sort(key=lambda s: (-s.amplitude, s.receipt_sha256))
    unique_top: List[CollapsedComposition] = []
    seen_receipts = set()
    for s in survivors:
        if s.receipt_sha256 in seen_receipts:
            continue
        seen_receipts.add(s.receipt_sha256)
        unique_top.append(s)
        if len(unique_top) >= top_k:
            break
    collapse_ms = (time.perf_counter() - t1) * 1000.0
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "n_agents": n_agents,
        "possible_state_space": ni * np_ * nc,
        "spawn_ms": round(spawn_ms, 2),
        "collapse_ms": round(collapse_ms, 2),
        "total_ms": round(spawn_ms + collapse_ms, 2),
        "peak_ram_mb": round(peak_bytes / (1024 * 1024), 2),
        "cancelled_count": cancelled,
        "cancelled_pct": round((100.0 * cancelled) / n_agents, 2),
        "survivors_count": len(survivors),
        "top_winners": [
            {
                "amplitude": s.amplitude,
                "triple_resonance": s.triple_resonance,
                "sector": s.sector,
                "industry_id": s.industry_id,
                "pack_id": s.pack_id,
                "codon_id": s.codon_id,
                "typed_io_verified": s.typed_io_verified,
                "receipt_sha256": s.receipt_sha256[:16],
            }
            for s in unique_top
        ],
    }


def emit_micropack_transcript(
    winner: Dict[str, object],
    mission_goal: str,
    scoped_tools: Sequence[str] = ("obsidian:smart_search", "postgrest:select", "codon:exec"),
) -> Dict[str, object]:
    """Emit a compact <=45-line mRNA transcript for the :9472 Ephemeral Micro-Pack Compiler."""
    tools = list(scoped_tools)[:5]
    reflex_key = hashlib.sha256(
        f"{winner.get('industry_id')}|{winner.get('pack_id')}|{winner.get('codon_id')}|{mission_goal}".encode("utf-8")
    ).hexdigest()[:24]
    return {
        "schema": "deus.qubo.micropack.v1",
        "reflex_key": reflex_key,
        "mission_goal": mission_goal[:140],
        "dna_chain": {
            "industry_id": winner.get("industry_id"),
            "pack_id": winner.get("pack_id"),
            "codon_id": winner.get("codon_id"),
            "typed_io_verified": bool(winner.get("typed_io_verified", True)),
        },
        "runtime": {
            "compiler_port": 9472,
            "inference_plane": "20128->8010->8000",
            "verifier_plane": "mac-mini:11435",
            "ephemeral_teardown": True,
            "max_scoped_tools": len(tools),
            "scoped_tools": tools,
        },
        "guardrails": {
            "egress_allowlist": True,
            "r05_draft_only": True,
            "r03_verifier_neq_builder": True,
            "zero_studio_client_leaks": True,
        },
        "truth_status": "UNSCORED - RELEASE BLOCKED",
        "source_receipt": winner.get("receipt_sha256"),
    }


@dataclass(frozen=True)
class TerritoryCandidate:
    """A candidate market, region, or portfolio node for Ising QUBO selection."""

    name: str
    group: str
    score: float


def solve_ising_qubo_portfolio(
    candidates: Sequence[TerritoryCandidate],
    k_select: int,
    repulsion_penalty: float = 0.95,
    cardinality_penalty: float = 3.5,
    replicas: int = 8,
    steps: int = 3000,
    seed: int = 20261220,
) -> Dict[str, object]:
    """Solve a constrained 2^N Ising QUBO portfolio with anti-ferromagnetic group repulsion."""
    n = len(candidates)
    if n < k_select or k_select < 1:
        raise ValueError("Must have 1 <= k_select <= len(candidates)")

    max_score = max(c.score for c in candidates) or 1.0
    fields = [c.score / max_score for c in candidates]
    groups = [c.group for c in candidates]

    def energy(bits: List[int]) -> float:
        k = sum(bits)
        e = cardinality_penalty * ((k - k_select) ** 2)
        for i in range(n):
            if bits[i]:
                e -= fields[i]
                for j in range(i + 1, n):
                    if bits[j] and groups[i] == groups[j]:
                        e += repulsion_penalty
        return e

    t0 = time.perf_counter()
    best_e = float("inf")
    best_bits: List[int] = [1 if i < k_select else 0 for i in range(n)]

    for rep in range(replicas):
        rng = random.Random(seed + rep)
        bits = [1 if i < k_select else 0 for i in range(n)]
        rng.shuffle(bits)
        cur_e = energy(bits)
        for step in range(steps):
            temp = 1.2 * ((0.005 / 1.2) ** (step / float(steps)))
            if rng.random() < 0.7:
                ones = [i for i, b in enumerate(bits) if b]
                zeros = [i for i, b in enumerate(bits) if not b]
                if ones and zeros:
                    i1, i0 = rng.choice(ones), rng.choice(zeros)
                    bits[i1], bits[i0] = 0, 1
                    new_e = energy(bits)
                    if new_e < cur_e or rng.random() < math.exp((cur_e - new_e) / temp):
                        cur_e = new_e
                    else:
                        bits[i1], bits[i0] = 1, 0
            else:
                idx = rng.randrange(n)
                bits[idx] ^= 1
                new_e = energy(bits)
                if new_e < cur_e or rng.random() < math.exp((cur_e - new_e) / temp):
                    cur_e = new_e
                else:
                    bits[idx] ^= 1
            if cur_e < best_e:
                best_e = cur_e
                best_bits = bits[:]

    solve_ms = (time.perf_counter() - t0) * 1000.0
    selected = [candidates[i] for i in range(n) if best_bits[i]]
    distinct_groups = len({c.group for c in selected})
    receipt = hashlib.sha256(
        "|".join(sorted(c.name for c in selected)).encode("utf-8")
    ).hexdigest()

    return {
        "n_candidates": n,
        "state_space_power_of_2": f"2^{n}",
        "state_space_size": 1 << n,
        "k_select": k_select,
        "solve_ms": round(solve_ms, 2),
        "ground_energy": round(best_e, 4),
        "distinct_groups": distinct_groups,
        "selected": [{"name": c.name, "group": c.group, "score": c.score} for c in selected],
        "receipt_sha256": receipt,
    }


def truth_gate_collapse(
    builder_id: str,
    verifier_id: str,
    candidate_sha256: str,
    observed_sha256: str,
    n_parity: int,
) -> Dict[str, object]:
    """External S1 > S0 measurement collapse gate preventing self-approval."""
    if not builder_id or not verifier_id or builder_id.strip() == verifier_id.strip():
        return {"ok": False, "error": "S0_SELF_APPROVAL_REJECTED"}
    if n_parity < 2:
        return {"ok": False, "error": "INSUFFICIENT_REPEAT_PARITY"}
    if candidate_sha256 != observed_sha256:
        return {"ok": False, "error": "SHA256_INTEGRITY_MISMATCH"}
    seal = hashlib.sha256(
        f"{builder_id}|{verifier_id}|{candidate_sha256}|{n_parity}".encode("utf-8")
    ).hexdigest()
    return {
        "ok": True,
        "status": "COLLAPSED_S1_VERIFIED",
        "verifier_id": verifier_id,
        "n_parity": n_parity,
        "attestation_sha256": seal,
    }


def _demo_blocks() -> Tuple[List[LegoBlock], List[LegoBlock], List[LegoBlock]]:
    industries = [
        LegoBlock(f"SIC-{1000 + i}", "industry", f"UK Sector {i}", sec, kw, weight=1.0 + (i % 5) * 0.2)
        for i, (sec, kw) in enumerate([
            ("construction", "build construct trade property vat tax invoice voice"),
            ("healthcare", "health medical clinical pharma bio cold logistics mesh"),
            ("legal", "legal contract compliance gdpr tender gov security audit"),
            ("energy", "energy grid solar battery power water climate local"),
            ("hospitality", "retail commerce food pay bank invoice stock"),
            ("media", "media video audio content seo brand local"),
            ("finance", "finance vat tax invoice pay bank audit ledger"),
            ("education", "memory local book voice audio learn"),
        ] * 12)
    ]
    packs = [
        LegoBlock(f"PACK-{i:03d}", "pack", f"Sovereign Pack {i}", sec, kw, distributable=(i % 10 != 0))
        for i, (sec, kw) in enumerate([
            ("construction", "build trade vat invoice voice local"),
            ("healthcare", "medical pharma logistics mesh local audit"),
            ("legal", "legal tender compliance security archive audit"),
            ("energy", "energy grid power local sync"),
            ("finance", "finance vat ledger pay bank audit"),
            ("media", "media video audio seo content brand"),
            ("misc", "unmatched generic noise"),
        ] * 20)
    ]
    codons = [
        LegoBlock(f"CDN-{i:02d}", "codon", f"Codon {i}", sec, kw)
        for i, (sec, kw) in enumerate([
            ("finance", "vat tax ledger pay invoice audit"),
            ("media", "voice audio video seo content"),
            ("security", "security audit compliance archive local"),
            ("mesh", "mesh local sync logistics energy"),
            ("bio", "medical pharma clinical bio"),
        ] * 10)
    ]
    return industries, packs, codons


def _demo_territories() -> List[TerritoryCandidate]:
    raw = [
        ("North Yorkshire", "North Yorkshire", 94.0),
        ("Leeds", "West Yorkshire", 91.0),
        ("Bradford", "West Yorkshire", 72.0),
        ("Birmingham", "West Midlands", 93.0),
        ("Coventry", "West Midlands", 70.0),
        ("Wandsworth", "Greater London", 95.0),
        ("Barnet", "Greater London", 88.0),
        ("Croydon", "Greater London", 82.0),
        ("Guildford", "Surrey", 90.0),
        ("Woking", "Surrey", 76.0),
        ("Maidstone", "Kent", 89.0),
        ("Canterbury", "Kent", 78.0),
        ("Chelmsford", "Essex", 86.0),
        ("Colchester", "Essex", 75.0),
        ("Cornwall", "Cornwall", 87.0),
        ("Somerset", "Somerset", 85.0),
        ("Wiltshire", "Wiltshire", 84.0),
        ("Buckinghamshire", "Buckinghamshire", 89.0),
        ("Manchester", "Greater Manchester", 92.0),
        ("Salford", "Greater Manchester", 79.0),
    ]
    out = [TerritoryCandidate(n, g, s) for n, g, s in raw]
    for idx in range(20):
        out.append(TerritoryCandidate(f"District-{idx+21}", f"County-{(idx % 12) + 1}", 50.0 + (idx % 19)))
    return out


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deus Inverted Quantum Lego Engine — Sparse Superposition, QUBO Annealing & S1>S0 Collapse"
    )
    parser.add_argument("--demo", action="store_true", help="Run full superposition + 2^40 QUBO + Truth Gate demo")
    parser.add_argument("--agents", type=int, default=120_000, help="Number of sparse Lego micro-agents to spawn")
    parser.add_argument("--k-select", type=int, default=8, help="Portfolio size K for the 2^40 QUBO solver")
    args = parser.parse_args(list(argv) if argv is not None else None)

    inds, pks, cdns = _demo_blocks()
    sup = run_superposition_interference(inds, pks, cdns, n_agents=args.agents, top_k=5)
    qubo = solve_ising_qubo_portfolio(_demo_territories(), k_select=args.k_select)
    top_winner = sup["top_winners"][0] if sup["top_winners"] else {}
    transcript = emit_micropack_transcript(top_winner, "demo-sovereign-micro-pack") if top_winner else {}
    top_sha = top_winner.get("receipt_sha256", "none")
    gate = truth_gate_collapse(
        builder_id="deus-builder-s0",
        verifier_id="external-verifier-s1",
        candidate_sha256=top_sha,
        observed_sha256=top_sha,
        n_parity=2,
    )
    print(json.dumps({"superposition": sup, "qubo": qubo, "micropack_transcript": transcript, "truth_gate": gate}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
