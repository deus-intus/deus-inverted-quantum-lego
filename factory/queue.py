"""File-based ticket queue of deus.qubo.micropack.v1 job sheets."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List


def load_queue(queue_dir: Path) -> List[Dict[str, object]]:
    tickets: List[Dict[str, object]] = []
    for path in sorted(Path(queue_dir).glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise ValueError(f"job sheet {path.name} must be a JSON object")
        payload.setdefault("ticket_id", path.stem)
        payload["_source_path"] = str(path)
        tickets.append(payload)
    return tickets
