"""Run a compiled micro-pack against a temp vault copy, then tear the copy down."""

from __future__ import annotations

import difflib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List


def snapshot_vault(vault: Path) -> Dict[str, str]:
    files: Dict[str, str] = {}
    for path in sorted(vault.rglob("*.md")):
        files[path.relative_to(vault).as_posix()] = path.read_text(encoding="utf-8")
    return files


def unified_diff(before: Dict[str, str], after: Dict[str, str]) -> str:
    chunks: List[str] = []
    names = sorted(set(before) | set(after))
    for name in names:
        left = before.get(name, "").splitlines(keepends=True)
        right = after.get(name, "").splitlines(keepends=True)
        if left == right:
            continue
        chunks.extend(
            difflib.unified_diff(left, right, fromfile=f"a/{name}", tofile=f"b/{name}")
        )
    return "".join(chunks)


def run_micropack(pack_dir: Path, vault_src: Path) -> Dict[str, object]:
    pack_dir = Path(pack_dir)
    job = json.loads((pack_dir / "job.json").read_text(encoding="utf-8"))
    tools = list((job.get("runtime") or {}).get("scoped_tools") or [])
    temp_dir = tempfile.mkdtemp(prefix="factory-vault-")
    result: Dict[str, object] = {
        "ticket_id": job.get("ticket_id"),
        "before": {},
        "after": {},
        "diff": "",
        "changed_files": [],
        "temp_dir": temp_dir,
        "torn_down": False,
        "error": "",
    }
    try:
        vault = Path(temp_dir) / "vault"
        shutil.copytree(vault_src, vault)
        before = snapshot_vault(vault)
        for name in tools:
            script = pack_dir / "tools" / f"{name}.py"
            proc = subprocess.run(
                [sys.executable, str(script), "--vault", str(vault), "--job", str(pack_dir / "job.json")],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode != 0:
                raise RuntimeError(f"tool {name} failed: {proc.stderr or proc.stdout}")
        after = snapshot_vault(vault)
        result["before"] = before
        result["after"] = after
        result["diff"] = unified_diff(before, after)
        result["changed_files"] = sorted(
            name for name in set(before) | set(after) if before.get(name) != after.get(name)
        )
    except Exception as exc:  # noqa: BLE001 — worker records the failure, then tears down
        result["error"] = str(exc)
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
        result["torn_down"] = not Path(temp_dir).exists()
    return result
