#!/usr/bin/env python3
"""CLI for the sandboxed overnight software factory."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from factory.constants import K_SELECT
from factory.night import DEFAULT_QUEUE, DEFAULT_VAULT, run_night


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sandboxed overnight software factory (offline)")
    parser.add_argument("--night", action="store_true", help="Run one offline sandbox night")
    parser.add_argument("--out", type=Path, default=None, help="Write the morning digest to this path")
    parser.add_argument("--k-select", type=int, default=K_SELECT, help="QUBO batch size")
    parser.add_argument("--queue", type=Path, default=DEFAULT_QUEUE)
    parser.add_argument("--vault", type=Path, default=DEFAULT_VAULT)
    args = parser.parse_args(argv)
    if not args.night:
        parser.error("pass --night to run the sandbox factory")
    report = run_night(queue_dir=args.queue, vault_dir=args.vault, k_select=args.k_select)
    digest = str(report["digest"])
    sys.stdout.write(digest)
    if not digest.endswith("\n"):
        sys.stdout.write("\n")
    if args.out is not None:
        args.out.write_text(digest if digest.endswith("\n") else digest + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
