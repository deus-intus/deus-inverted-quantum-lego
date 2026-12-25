"""Stdlib micro-pack tools. Each tool reads the compiled job sheet and a vault path."""

from __future__ import annotations

TOOL_SOURCES = {
    "scan_notes": '''#!/usr/bin/env python3
from __future__ import annotations
import argparse
from pathlib import Path

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--vault", required=True)
    p.add_argument("--job", required=True)
    args = p.parse_args()
    vault = Path(args.vault)
    notes = sorted(path.relative_to(vault).as_posix() for path in vault.rglob("*.md"))
    print("\\n".join(notes))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
''',
    "scan_wikilinks": '''#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, re
from pathlib import Path

LINK = re.compile(r"\\[\\[([^\\]|#]+)(?:[|#][^\\]]*)?\\]\\]")

def notes(vault: Path):
    return {path.relative_to(vault).as_posix(): path for path in vault.rglob("*.md")}

def resolve(target: str, index):
    raw = target.strip()
    if raw.endswith(".md"):
        raw = raw[:-3]
    for key in index:
        stem = key[:-3] if key.endswith(".md") else key
        if stem == raw or Path(stem).name == raw:
            return key
    return None

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--vault", required=True)
    p.add_argument("--job", required=True)
    args = p.parse_args()
    vault = Path(args.vault)
    index = notes(vault)
    broken = []
    for rel, path in index.items():
        for match in LINK.finditer(path.read_text(encoding="utf-8")):
            if resolve(match.group(1), index) is None:
                broken.append(f"{rel} -> {match.group(1)}")
    print(json.dumps({"broken": broken}))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
''',
    "rewrite_wikilink": '''#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path

def safe(vault: Path, rel: str) -> Path:
    vault = vault.resolve()
    path = (vault / rel).resolve()
    if path != vault and vault not in path.parents:
        raise SystemExit("path escapes vault")
    return path

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--vault", required=True)
    p.add_argument("--job", required=True)
    args = p.parse_args()
    job = json.loads(Path(args.job).read_text(encoding="utf-8"))
    adm = job["admission"]
    path = safe(Path(args.vault), adm["file"])
    text = path.read_text(encoding="utf-8")
    old = f"[[{adm['broken']}]]"
    new = f"[[{adm['replacement']}]]"
    if old not in text:
        raise SystemExit("broken wikilink not found")
    path.write_text(text.replace(old, new), encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
''',
    "add_frontmatter": '''#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path

def safe(vault: Path, rel: str) -> Path:
    vault = vault.resolve()
    path = (vault / rel).resolve()
    if path != vault and vault not in path.parents:
        raise SystemExit("path escapes vault")
    return path

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--vault", required=True)
    p.add_argument("--job", required=True)
    args = p.parse_args()
    job = json.loads(Path(args.job).read_text(encoding="utf-8"))
    vault = Path(args.vault)
    for rel in job["admission"]["files"]:
        path = safe(vault, rel)
        text = path.read_text(encoding="utf-8")
        if text.startswith("---"):
            continue
        path.write_text("---\\ntype: note\\n---\\n" + text, encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
''',
    "link_orphan": '''#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path

def safe(vault: Path, rel: str) -> Path:
    vault = vault.resolve()
    path = (vault / rel).resolve()
    if path != vault and vault not in path.parents:
        raise SystemExit("path escapes vault")
    return path

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--vault", required=True)
    p.add_argument("--job", required=True)
    args = p.parse_args()
    job = json.loads(Path(args.job).read_text(encoding="utf-8"))
    adm = job["admission"]
    path = safe(Path(args.vault), adm["index"])
    text = path.read_text(encoding="utf-8")
    link = f"[[{adm['orphan']}]]"
    if link not in text:
        path.write_text(text.rstrip() + "\\n- " + link + "\\n", encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
''',
    "normalize_keys": '''#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, re
from pathlib import Path

def safe(vault: Path, rel: str) -> Path:
    vault = vault.resolve()
    path = (vault / rel).resolve()
    if path != vault and vault not in path.parents:
        raise SystemExit("path escapes vault")
    return path

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--vault", required=True)
    p.add_argument("--job", required=True)
    args = p.parse_args()
    job = json.loads(Path(args.job).read_text(encoding="utf-8"))
    path = safe(Path(args.vault), job["admission"]["file"])
    text = path.read_text(encoding="utf-8")
    path.write_text(re.sub(r"(?m)^Type:", "type:", text, count=1), encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
''',
    "record_diff": '''#!/usr/bin/env python3
from __future__ import annotations
import argparse

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--vault", required=True)
    p.add_argument("--job", required=True)
    p.parse_args()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
''',
}
