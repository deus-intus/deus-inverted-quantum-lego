"""Shared sandbox limits and labels."""

from __future__ import annotations

TRUTH_SCORE = "Truth Score: UNSCORED — AWAITING INDEPENDENT BLIND VERIFIER"
SCHEMA = "deus.qubo.micropack.v1"
MAX_JOB_SHEET_LINES = 45
MAX_TOOLS = 5
BUILDER_ID = "factory-builder"
VERIFIER_ID = "factory-blind-verifier"
VAULT_IO = "markdown_brief"
N_RUNS = 2
K_SELECT = 3

ALLOWED_ACTIONS = frozenset(
    {
        "fix_wikilinks",
        "add_frontmatter",
        "link_orphan",
        "normalize_keys",
    }
)
ALLOWED_TOOLS = frozenset(
    {
        "scan_notes",
        "scan_wikilinks",
        "rewrite_wikilink",
        "add_frontmatter",
        "link_orphan",
        "normalize_keys",
        "record_diff",
    }
)
LIVE_MARKERS = (
    ":9472",
    ":20128",
    ":8010",
    ":8000",
    "tailscale",
    "n8n",
    "teemill",
    "stripe",
)
