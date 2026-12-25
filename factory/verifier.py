"""Blind verifier. Sees only before/after vault snapshots, never builder claims."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Dict, List, Mapping, Sequence

from deus_inverted_quantum_lego import truth_gate_collapse
from factory.constants import TRUTH_SCORE

LINK = re.compile(r"\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]")


def _resolve(target: str, names: Sequence[str]) -> str | None:
    raw = target.strip()
    if raw.endswith(".md"):
        raw = raw[:-3]
    matches = []
    for key in names:
        stem = key[:-3] if key.endswith(".md") else key
        if stem == raw or Path(stem).name == Path(raw).name:
            matches.append(key)
    if len(matches) == 1:
        return matches[0]
    if raw in {key[:-3] if key.endswith(".md") else key for key in names}:
        for key in names:
            stem = key[:-3] if key.endswith(".md") else key
            if stem == raw:
                return key
    return None


def score_vault(files: Mapping[str, str]) -> Dict[str, float]:
    names = list(files)
    inbound = {name: 0 for name in names}
    broken = 0
    missing_fm = 0
    bad_keys = 0
    for name, text in files.items():
        if not text.startswith("---"):
            missing_fm += 1
        elif re.search(r"(?m)^Type:", text.split("---", 2)[1] if text.count("---") >= 2 else ""):
            bad_keys += 1
        for match in LINK.finditer(text):
            resolved = _resolve(match.group(1), names)
            if resolved is None:
                broken += 1
            elif resolved != name:
                inbound[resolved] += 1
    orphans = sum(1 for name, count in inbound.items() if count == 0 and name != "Index.md")
    quality = 1000.0 - (20.0 * broken) - (10.0 * missing_fm) - (5.0 * orphans) - (3.0 * bad_keys)
    return {
        "broken_wikilinks": float(broken),
        "missing_frontmatter": float(missing_fm),
        "orphans": float(orphans),
        "bad_keys": float(bad_keys),
        "quality": quality,
    }


def _independent_score(files: Mapping[str, str]) -> Dict[str, float]:
    fresh = {str(k): str(v) for k, v in dict(files).items()}
    return score_vault(fresh)


def _snapshot_sha(files: Mapping[str, str]) -> str:
    blob = "\n".join(f"{k}\n{files[k]}" for k in sorted(files))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def verify_blind(
    runs: Sequence[Mapping[str, Mapping[str, str]]],
    builder_id: str,
    verifier_id: str,
) -> Dict[str, object]:
    n_runs = len(runs)
    base = {
        "n_runs": n_runs,
        "truth_status": TRUTH_SCORE,
        "builder_id": builder_id,
        "verifier_id": verifier_id,
        "s0": None,
        "s1": None,
        "verdict": "FAIL",
        "error": "",
    }
    if n_runs < 2:
        base["error"] = "INSUFFICIENT_REPEAT_PARITY"
        return base
    if not builder_id or not verifier_id or builder_id.strip() == verifier_id.strip():
        base["error"] = "S0_SELF_APPROVAL_REJECTED"
        return base

    measured: List[Dict[str, float]] = []
    after_hashes: List[str] = []
    for run in runs:
        before = run.get("before") or {}
        after = run.get("after") or {}
        s0 = _independent_score(before)
        s1 = _independent_score(after)
        measured.append({"s0": s0["quality"], "s1": s1["quality"], "s0_detail": s0, "s1_detail": s1})
        after_hashes.append(_snapshot_sha(after))

    s0_vals = [item["s0"] for item in measured]
    s1_vals = [item["s1"] for item in measured]
    base["s0"] = s0_vals[0]
    base["s1"] = min(s1_vals)
    base["runs"] = [
        {"s0": item["s0"], "s1": item["s1"], "s0_detail": item["s0_detail"], "s1_detail": item["s1_detail"]}
        for item in measured
    ]

    if len(set(after_hashes)) != 1:
        base["error"] = "REPEAT_PARITY_MISMATCH"
        return base
    if any(item["s1"] <= item["s0"] for item in measured):
        base["error"] = "S1_NOT_GREATER_THAN_S0"
        return base

    gate = truth_gate_collapse(
        builder_id=builder_id,
        verifier_id=verifier_id,
        candidate_sha256=after_hashes[0],
        observed_sha256=after_hashes[-1],
        n_parity=n_runs,
    )
    if not gate.get("ok"):
        base["error"] = str(gate.get("error") or "TRUTH_GATE_REJECTED")
        return base

    base["verdict"] = "PASS"
    base["error"] = ""
    return base
