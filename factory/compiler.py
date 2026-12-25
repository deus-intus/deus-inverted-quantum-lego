"""Local stand-in for the :9472 compiler. Reads the job sheet and writes a micro-pack."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

from factory.admit import pretty_line_count
from factory.constants import MAX_JOB_SHEET_LINES, MAX_TOOLS, SCHEMA, TRUTH_SCORE
from factory.tools import TOOL_SOURCES


class CompileError(ValueError):
    """Raised when a job sheet cannot be compiled into a legal micro-pack."""


def _public_sheet(job_sheet: Dict[str, object]) -> Dict[str, object]:
    return {k: v for k, v in job_sheet.items() if not str(k).startswith("_")}


def compile_micropack(job_sheet: Dict[str, object], dest_dir: Path) -> Path:
    sheet = _public_sheet(job_sheet)
    if sheet.get("schema") != SCHEMA:
        raise CompileError("SCHEMA_MISMATCH")
    if pretty_line_count(sheet) > MAX_JOB_SHEET_LINES:
        raise CompileError("JOB_SHEET_EXCEEDS_45_LINES")

    runtime = sheet.get("runtime") if isinstance(sheet.get("runtime"), dict) else {}
    tools = list(runtime.get("scoped_tools") or [])
    if not tools:
        raise CompileError("NO_SCOPED_TOOLS")
    if len(tools) > MAX_TOOLS:
        raise CompileError("MICRO_PACK_EXCEEDS_5_TOOLS")
    missing = [name for name in tools if name not in TOOL_SOURCES]
    if missing:
        raise CompileError("UNKNOWN_TOOL")

    ticket_id = str(sheet.get("ticket_id") or "ticket")
    pack_dir = Path(dest_dir) / ticket_id
    tools_dir = pack_dir / "tools"
    tools_dir.mkdir(parents=True, exist_ok=True)

    (pack_dir / "job.json").write_text(json.dumps(sheet, indent=2) + "\n", encoding="utf-8")
    skill_lines = [
        f"# Micro-pack {ticket_id}",
        "",
        f"Mission: {sheet.get('mission_goal', '')}",
        f"Schema: {SCHEMA}",
        "Compiler: local sandbox stub. The live :9472 compiler is not connected.",
        f"Tools ({len(tools)} / {MAX_TOOLS}):",
    ]
    for name in tools:
        skill_lines.append(f"- tools/{name}.py")
        (tools_dir / f"{name}.py").write_text(TOOL_SOURCES[name], encoding="utf-8")
    skill_lines.extend(
        [
            "",
            "Egress allowlist: empty.",
            "Teardown: required after the worker records a diff.",
            TRUTH_SCORE,
            "",
        ]
    )
    (pack_dir / "SKILL.md").write_text("\n".join(skill_lines), encoding="utf-8")

    written_tools = [p for p in tools_dir.iterdir() if p.is_file()]
    if len(written_tools) > MAX_TOOLS:
        raise CompileError("MICRO_PACK_EXCEEDS_5_TOOLS")
    return pack_dir
