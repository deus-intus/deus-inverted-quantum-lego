"""Deus Inverted Quantum Lego Engine — Zero-Dependency Python Reference Implementation.

Applies quantum-algorithmic structure (Superposition, Constructive/Destructive
Interference, Typed I/O Schema Compatibility, Ising QUBO Annealing, Compact mRNA
Micro-Pack Transcripts, and External S1 > S0 Measurement Collapse) over compact
classical Lego software primitives at zero cloud cost.

Honest Calibration:
    This library does NOT claim cryogenic physical qubits. It runs deterministic
    classical quantum-inspired combinatorial optimization in standard Python
    (zero pip dependencies). It scores every combination rather than a sample.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
import time
from collections import defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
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


@lru_cache(maxsize=64)
def _keyword_patterns(domains: Tuple[str, ...]) -> Tuple["re.Pattern[str]", ...]:
    # A keyword must start a word: "vat" matches "VAT" and "vat-registered",
    # never the middle of "private"; stems such as "construct" still match "construction".
    return tuple(re.compile(r"\b" + re.escape(kw)) for kw in domains)


def domain_bitmask(text: str, domains: Sequence[str] = DEFAULT_DOMAINS) -> int:
    """Encode a block's domain signature as a compact integer bitmask (word-start matching)."""
    tl = (text or "").lower()
    mask = 0
    for idx, pat in enumerate(_keyword_patterns(tuple(domains))):
        if pat.search(tl):
            mask |= 1 << idx
    return mask


def _cosine(a: Sequence[float], b: Sequence[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def gene_masks_from_vectors(
    block_vectors: Dict[str, Sequence[float]],
    gene_vectors: Sequence[Sequence[float]],
    max_genes: int = 3,
) -> Dict[str, int]:
    """Assign each block to its closest genes by meaning and return a gene bitmask per block.

    ``gene_vectors[i]`` is the embedding of gene (category) ``i``; ``block_vectors`` maps
    block_id to the embedding of that block's text. Every block receives at least one gene,
    so no block is silently excluded because its wording missed a keyword list.
    Bring vectors from any embedding model; this function has no dependencies.
    """
    if max_genes < 1:
        raise ValueError("max_genes must be >= 1")
    if len(gene_vectors) > 63:
        raise ValueError("at most 63 genes are supported")
    masks: Dict[str, int] = {}
    for block_id, vec in block_vectors.items():
        sims = sorted(((_cosine(vec, g), i) for i, g in enumerate(gene_vectors)), key=lambda s: (-s[0], s[1]))
        mask = 0
        for _, i in sims[:max_genes]:
            mask |= 1 << i
        masks[block_id] = mask
    return masks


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
    gene_mask: int = -1  # set >= 0 to use a precomputed gene mask (e.g. from gene_masks_from_vectors)
    genes: Tuple[float, ...] = ()  # graded gene strengths (e.g. from gene_strengths_from_vectors)
    mask: int = field(init=False)
    in_mask: int = field(init=False)
    out_mask: int = field(init=False)

    def __post_init__(self) -> None:
        mask = self.gene_mask if self.gene_mask >= 0 else domain_bitmask(f"{self.label} {self.sector} {self.text}")
        object.__setattr__(self, "mask", mask)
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


def _signature(block: LegoBlock) -> Tuple[int, int, int, bool, bool, float]:
    return (block.mask, block.in_mask, block.out_mask, block.distributable, block.verified, block.weight)


def _score(ind: LegoBlock, pk: LegoBlock, cd: LegoBlock) -> Tuple[float, int] | None:
    """Score one industry/pack/codon triple; None means the triple is cancelled."""
    if not (ind.distributable and pk.distributable and cd.distributable):
        return None
    if not (ind.verified and pk.verified and cd.verified):
        return None
    if not interfaces_compatible(ind, pk) or not interfaces_compatible(pk, cd):
        return None
    m_ip = ind.mask & pk.mask
    if m_ip == 0:
        return None
    m_pc = pk.mask & cd.mask
    m_ic = ind.mask & cd.mask
    if m_pc == 0 and m_ic == 0:
        return None
    r3 = bin(m_ip & cd.mask).count("1")
    typed_bonus = 2.0 if (ind.out_mask and pk.in_mask) or (pk.out_mask and cd.in_mask) else 0.0
    amplitude = (
        (r3 * 4.0)
        + (bin(m_ip).count("1") * 1.8)
        + (bin(m_pc).count("1") * 1.5)
        + (bin(m_ic).count("1") * 1.2)
        + typed_bonus
        + 0.1 * (ind.weight + pk.weight + cd.weight)
    )
    return round(amplitude, 4), r3


def run_full_interference(
    industries: Sequence[LegoBlock],
    packs: Sequence[LegoBlock],
    codons: Sequence[LegoBlock],
    top_k: int = 10,
) -> Dict[str, object]:
    """Score every industry x pack x codon combination exactly, with no sampling.

    Blocks with identical signatures (gene mask, interfaces, rights, weight) always score the
    same, so each group of identical triples is scored once and counted by size. The counts
    and the ranking are exactly what scoring every triple one by one would give.
    """
    if not industries or not packs or not codons:
        raise ValueError("industries, packs, and codons must all be non-empty")
    if top_k < 1:
        raise ValueError("top_k must be >= 1")

    t0 = time.perf_counter()
    groups: List[Dict[tuple, List[LegoBlock]]] = []
    for blocks in (industries, packs, codons):
        g: Dict[tuple, List[LegoBlock]] = defaultdict(list)
        for blk in blocks:
            g[_signature(blk)].append(blk)
        for members in g.values():
            members.sort(key=lambda x: x.block_id)
        groups.append(g)
    gi, gp, gc = groups

    total = len(industries) * len(packs) * len(codons)
    survivors = 0
    scored: List[Tuple[float, int, List[LegoBlock], List[LegoBlock], List[LegoBlock]]] = []
    for li in gi.values():
        for lp in gp.values():
            for lc in gc.values():
                res = _score(li[0], lp[0], lc[0])
                if res is None:
                    continue
                survivors += len(li) * len(lp) * len(lc)
                scored.append((res[0], res[1], li, lp, lc))

    scored.sort(key=lambda s: (-s[0], s[2][0].block_id, s[3][0].block_id, s[4][0].block_id))
    winners: List[Dict[str, object]] = []
    for amplitude, r3, li, lp, lc in scored:
        tied = len(li) * len(lp) * len(lc)
        for ind in li:
            for pk in lp:
                for cd in lc:
                    receipt = hashlib.sha256(f"{ind.block_id}|{pk.block_id}|{cd.block_id}".encode("utf-8")).hexdigest()
                    winners.append({
                        "amplitude": amplitude,
                        "triple_resonance": r3,
                        "tied_combinations": tied,
                        "sector": ind.sector,
                        "industry_id": ind.block_id,
                        "pack_id": pk.block_id,
                        "codon_id": cd.block_id,
                        "typed_io_verified": True,
                        "receipt_sha256": receipt[:16],
                    })
                    if len(winners) >= top_k:
                        break
                if len(winners) >= top_k:
                    break
            if len(winners) >= top_k:
                break
        if len(winners) >= top_k:
            break
    total_ms = (time.perf_counter() - t0) * 1000.0

    cancelled = total - survivors
    return {
        "combinations_total": total,
        "combinations_checked": total,
        "coverage": "every combination",
        "distinct_signatures": {"industries": len(gi), "packs": len(gp), "codons": len(gc)},
        "total_ms": round(total_ms, 2),
        "cancelled_count": cancelled,
        "cancelled_pct": round((100.0 * cancelled) / total, 4),
        "survivors_count": survivors,
        "top_winners": winners,
    }


def gene_strengths_from_vectors(
    block_vectors: Dict[str, Sequence[float]],
    gene_vectors: Sequence[Sequence[float]],
) -> Dict[str, Tuple[float, ...]]:
    """Graded gene profile per block: how much MORE than typical a block matches each gene.

    For each gene, similarities are standardised across all blocks passed in, so a broad gene
    that matches everything ("magnet") gives most blocks a strength near zero, while a block
    that stands out for that gene gets a high strength. Negative values are clipped to zero
    and each profile is scaled to unit length. Pass every block (all kinds) in one call so
    they share the same baseline.
    """
    ids = list(block_vectors)
    if not ids or not gene_vectors:
        raise ValueError("block_vectors and gene_vectors must be non-empty")
    sims = [[_cosine(block_vectors[b], g) for g in gene_vectors] for b in ids]
    n_genes = len(gene_vectors)
    means = [sum(row[j] for row in sims) / len(ids) for j in range(n_genes)]
    stds = [
        math.sqrt(sum((row[j] - means[j]) ** 2 for row in sims) / len(ids)) or 1.0
        for j in range(n_genes)
    ]
    out: Dict[str, Tuple[float, ...]] = {}
    for b, row in zip(ids, sims):
        z = [max(0.0, (row[j] - means[j]) / stds[j]) for j in range(n_genes)]
        norm = math.sqrt(sum(v * v for v in z))
        out[b] = tuple(v / norm for v in z) if norm else tuple(0.0 for _ in z)
    return out


def _strength(ind: LegoBlock, pk: LegoBlock, cd: LegoBlock, triple_weight: float) -> float | None:
    """Graded score for one triple; None if a hard gate (rights, verification, typed I/O) fails."""
    if not (ind.distributable and pk.distributable and cd.distributable):
        return None
    if not (ind.verified and pk.verified and cd.verified):
        return None
    if not interfaces_compatible(ind, pk) or not interfaces_compatible(pk, cd):
        return None
    a, b, c = ind.genes, pk.genes, cd.genes
    pair = sum(x * y for x, y in zip(a, b)) + sum(y * z for y, z in zip(b, c)) + sum(x * z for x, z in zip(a, c))
    triple = sum(x * y * z for x, y, z in zip(a, b, c))
    return pair + triple_weight * triple


def run_strength_interference(
    industries: Sequence[LegoBlock],
    packs: Sequence[LegoBlock],
    codons: Sequence[LegoBlock],
    top_k: int = 10,
    triple_weight: float = 2.0,
    use_numpy: bool | None = None,
) -> Dict[str, object]:
    """Score every combination with graded gene strengths and return the exact top_k.

    score = (industry.pack + pack.codon + industry.codon) + triple_weight * sum(i*p*c over genes)
    The pairwise terms reward each pair sharing strong genes; the triple term rewards all three
    sharing the SAME gene. Scores are continuous, so rankings separate instead of tying.
    Uses numpy when available (same results, faster); otherwise pure Python.
    """
    if not industries or not packs or not codons:
        raise ValueError("industries, packs, and codons must all be non-empty")
    n_genes = len(industries[0].genes)
    if n_genes == 0 or any(len(b.genes) != n_genes for b in (*industries, *packs, *codons)):
        raise ValueError("every block needs a genes profile of the same length")
    if use_numpy is None:
        try:
            import numpy  # noqa: F401
            use_numpy = True
        except ImportError:
            use_numpy = False

    t0 = time.perf_counter()
    total = len(industries) * len(packs) * len(codons)
    # (score, i, p, c) candidates; exact top_k kept with a deterministic tie-break
    candidates: List[Tuple[float, int, int, int]] = []
    gated = 0
    if use_numpy:
        import numpy as np

        I = np.array([b.genes for b in industries], dtype=np.float64)
        P = np.array([b.genes for b in packs], dtype=np.float64)
        C = np.array([b.genes for b in codons], dtype=np.float64)
        ok_i = np.array([b.distributable and b.verified for b in industries])
        ok_p = np.array([b.distributable and b.verified for b in packs])
        ok_c = np.array([b.distributable and b.verified for b in codons])
        PC = P @ C.T
        io_pc = np.array([[interfaces_compatible(p, c) for c in codons] for p in packs])
        gate_pc = io_pc & ok_p[:, None] & ok_c[None, :]
        for ii, ind in enumerate(industries):
            io_ip = np.array([interfaces_compatible(ind, p) for p in packs])
            gate = gate_pc & io_ip[:, None] & bool(ok_i[ii])
            gated += int(gate.size - gate.sum())
            if not gate.any():
                continue
            s = (P @ I[ii])[:, None] + PC + (C @ I[ii])[None, :] + triple_weight * ((P * I[ii]) @ C.T)
            s = np.where(gate, s, -np.inf)
            flat = s.ravel()
            k = min(top_k, int(gate.sum()))
            kth = -np.partition(-flat, k - 1)[k - 1]
            # keep every entry tied with the k-th score so the global tie-break stays exact
            idx = np.nonzero(flat >= kth - 1e-9)[0]
            for f in idx:
                if np.isfinite(flat[f]):
                    pi, ci = divmod(int(f), len(codons))
                    candidates.append((float(flat[f]), ii, pi, ci))
            if len(candidates) > 4 * top_k:
                candidates.sort(key=lambda t: (-round(t[0], 9), t[1], t[2], t[3]))
                del candidates[top_k:]
    else:
        for ii, ind in enumerate(industries):
            for pi, pk in enumerate(packs):
                for ci, cd in enumerate(codons):
                    sc = _strength(ind, pk, cd, triple_weight)
                    if sc is None:
                        gated += 1
                        continue
                    candidates.append((sc, ii, pi, ci))
                if len(candidates) > 4 * top_k:
                    candidates.sort(key=lambda t: (-round(t[0], 9), t[1], t[2], t[3]))
                    del candidates[top_k:]
    candidates.sort(key=lambda t: (-round(t[0], 9), t[1], t[2], t[3]))
    total_ms = (time.perf_counter() - t0) * 1000.0

    winners = []
    for sc, ii, pi, ci in candidates[:top_k]:
        ind, pk, cd = industries[ii], packs[pi], codons[ci]
        contrib = sorted(
            range(n_genes),
            key=lambda g: -(ind.genes[g] * pk.genes[g] + pk.genes[g] * cd.genes[g] + ind.genes[g] * cd.genes[g]
                            + triple_weight * ind.genes[g] * pk.genes[g] * cd.genes[g]),
        )
        receipt = hashlib.sha256(f"{ind.block_id}|{pk.block_id}|{cd.block_id}".encode("utf-8")).hexdigest()
        winners.append({
            "score": round(sc, 6),
            "sector": ind.sector,
            "industry_id": ind.block_id,
            "pack_id": pk.block_id,
            "codon_id": cd.block_id,
            "top_genes": contrib[:3],
            "receipt_sha256": receipt[:16],
        })
    return {
        "combinations_total": total,
        "combinations_checked": total,
        "coverage": "every combination",
        "scoring": "graded gene strengths",
        "engine": "numpy" if use_numpy else "pure-python",
        "gated_out_count": gated,
        "total_ms": round(total_ms, 2),
        "top_winners": winners,
    }


def run_superposition_interference(
    industries: Sequence[LegoBlock],
    packs: Sequence[LegoBlock],
    codons: Sequence[LegoBlock],
    n_agents: int | None = None,
    top_k: int = 10,
) -> Dict[str, object]:
    """Backward-compatible name for run_full_interference.

    Earlier versions scored a formula-generated slice of ``n_agents`` triples. This now checks
    every combination; ``n_agents`` is accepted only so existing callers keep working.
    """
    return run_full_interference(industries, packs, codons, top_k=top_k)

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


def solve_grouped_qubo_exact(
    candidates: Sequence[TerritoryCandidate],
    k_select: int,
    repulsion_penalty: float = 0.95,
    cardinality_penalty: float = 3.5,
) -> Dict[str, object]:
    """Solve the group-repulsion portfolio QUBO exactly over all 2^N selections.

    This uses the same energy as solve_ising_qubo_portfolio. Because repulsion only applies
    inside a group, the best way to take j members of a group is always its j highest scores,
    and groups can be combined by dynamic programming over the selection count. The result is
    the proven minimum over every possible selection, without enumerating them one by one.
    It applies only to this group-separable energy; general QUBOs still need the annealer.
    """
    n = len(candidates)
    if n < k_select or k_select < 1:
        raise ValueError("Must have 1 <= k_select <= len(candidates)")
    t0 = time.perf_counter()
    max_score = max(c.score for c in candidates) or 1.0
    by_group: Dict[str, List[int]] = defaultdict(list)
    for idx, c in enumerate(candidates):
        by_group[c.group].append(idx)

    # best[count] = (energy without cardinality term, chosen indices)
    best: Dict[int, Tuple[float, Tuple[int, ...]]] = {0: (0.0, ())}
    for group in sorted(by_group):
        members = sorted(by_group[group], key=lambda i: (-candidates[i].score, i))
        options = [(0, 0.0, ())]
        running = 0.0
        for j in range(1, len(members) + 1):
            running -= candidates[members[j - 1]].score / max_score
            options.append((j, running + repulsion_penalty * j * (j - 1) / 2.0, tuple(members[:j])))
        nxt: Dict[int, Tuple[float, Tuple[int, ...]]] = {}
        for count, (energy, chosen) in best.items():
            for j, e_opt, pick in options:
                cand = (energy + e_opt, chosen + pick)
                if count + j not in nxt or cand[0] < nxt[count + j][0] - 1e-12:
                    nxt[count + j] = cand
        best = nxt

    final = min(
        ((e + cardinality_penalty * (k - k_select) ** 2, k, chosen) for k, (e, chosen) in best.items()),
        key=lambda t: (t[0], t[1]),
    )
    solve_ms = (time.perf_counter() - t0) * 1000.0
    selected = [candidates[i] for i in sorted(final[2])]
    receipt = hashlib.sha256("|".join(sorted(c.name for c in selected)).encode("utf-8")).hexdigest()
    return {
        "n_candidates": n,
        "state_space_power_of_2": f"2^{n}",
        "coverage": "every selection (exact)",
        "k_select": k_select,
        "solve_ms": round(solve_ms, 2),
        "ground_energy": round(final[0], 4),
        "distinct_groups": len({c.group for c in selected}),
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
        description="Deus Inverted Quantum Lego Engine — full-coverage interference, exact grouped QUBO & S1>S0 gate"
    )
    parser.add_argument("--demo", action="store_true", help="Score every demo combination, solve the demo QUBO exactly, run the gate format check")
    parser.add_argument("--agents", type=int, default=None, help=argparse.SUPPRESS)  # accepted for old callers; ignored
    parser.add_argument("--k-select", type=int, default=8, help="Portfolio size K for the QUBO")
    args = parser.parse_args(list(argv) if argv is not None else None)

    inds, pks, cdns = _demo_blocks()
    sup = run_full_interference(inds, pks, cdns, top_k=5)
    territories = _demo_territories()
    qubo = solve_grouped_qubo_exact(territories, k_select=args.k_select)
    annealed = solve_ising_qubo_portfolio(territories, k_select=args.k_select)
    qubo["annealer_check"] = {
        "ground_energy": annealed["ground_energy"],
        "matches_exact": abs(annealed["ground_energy"] - qubo["ground_energy"]) < 1e-9,
    }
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
    gate["demo_note"] = (
        "Format check only: this demo supplies both ids and the same hash, so it always passes. "
        "Real verification needs an independent party computing observed_sha256 itself."
    )
    print(json.dumps({"superposition": sup, "qubo": qubo, "micropack_transcript": transcript, "truth_gate": gate}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
