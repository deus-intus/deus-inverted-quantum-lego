"""Sandbox overnight-factory tests. Offline, stdlib only, no live services."""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_VAULT = ROOT / "tests" / "fixtures" / "synthetic-vault"
QUEUE_DIR = ROOT / "factory" / "queue"
AGENTS_MD = ROOT / "AGENTS.md"
TRUTH_LINE = "Truth Score: UNSCORED — AWAITING INDEPENDENT BLIND VERIFIER"
FORBIDDEN_PHRASE = "God within"


def _pretty_lines(payload: object) -> int:
    return len(json.dumps(payload, indent=2).splitlines())


class TestFactorySandbox(unittest.TestCase):
    def test_agents_md_rules_and_line_limit(self) -> None:
        text = AGENTS_MD.read_text(encoding="utf-8")
        lines = text.splitlines()
        self.assertLessEqual(len(lines), 45)
        self.assertIn("draft", text.lower())
        self.assertIn("secret", text.lower())
        self.assertIn("builder", text.lower())
        self.assertIn("verifier", text.lower())
        self.assertIn("egress", text.lower())
        self.assertIn("unverified", text.lower())
        self.assertIn(TRUTH_LINE, text)
        self.assertIn("Awaken the Power Within", text)
        self.assertNotIn(FORBIDDEN_PHRASE, text)
        self.assertIn("physical qubits", text.lower())

    def test_seeded_job_sheets_are_micropack_v1_and_compact(self) -> None:
        sheets = sorted(QUEUE_DIR.glob("*.json"))
        self.assertGreaterEqual(len(sheets), 6)
        unsafe = 0
        for path in sheets:
            payload = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(payload["schema"], "deus.qubo.micropack.v1")
            self.assertLessEqual(_pretty_lines(payload), 45)
            self.assertLessEqual(len(payload["runtime"]["scoped_tools"]), 5)
            self.assertEqual(payload["truth_status"], TRUTH_LINE)
            if payload.get("admission", {}).get("unsafe"):
                unsafe += 1
        self.assertGreaterEqual(unsafe, 1)

    def test_unsafe_or_mismatched_ticket_is_rejected(self) -> None:
        from factory.queue import load_queue
        from factory.admit import admit_tickets

        tickets = load_queue(QUEUE_DIR)
        admitted, rejected = admit_tickets(tickets)
        rejected_ids = {item["ticket_id"] for item in rejected}
        admitted_ids = {item["ticket_id"] for item in admitted}
        self.assertTrue(any("UNSAFE" in tid or "MISMATCH" in tid for tid in rejected_ids))
        self.assertTrue(rejected)
        for item in rejected:
            self.assertTrue(item["reason"])
            self.assertNotIn(item["ticket_id"], admitted_ids)

    def test_compiler_reads_job_sheet_and_enforces_limits(self) -> None:
        from factory.compiler import CompileError, compile_micropack

        good = json.loads((QUEUE_DIR / "T-WIKI-OS.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            pack = compile_micropack(good, Path(tmp))
            self.assertTrue((pack / "SKILL.md").is_file())
            tools = [p for p in (pack / "tools").iterdir() if p.is_file()]
            self.assertGreaterEqual(len(tools), 1)
            self.assertLessEqual(len(tools), 5)
            skill = (pack / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(good["ticket_id"], skill)
            self.assertIn(TRUTH_LINE, skill)
            copied = json.loads((pack / "job.json").read_text(encoding="utf-8"))
            self.assertEqual(copied["ticket_id"], good["ticket_id"])

        too_many = json.loads(json.dumps(good))
        too_many["runtime"]["scoped_tools"] = [f"tool_{i}" for i in range(6)]
        too_many["runtime"]["max_scoped_tools"] = 6
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(CompileError):
                compile_micropack(too_many, Path(tmp))

        too_long = json.loads(json.dumps(good))
        too_long["padding"] = [f"line-{i}" for i in range(50)]
        self.assertGreater(_pretty_lines(too_long), 45)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(CompileError):
                compile_micropack(too_long, Path(tmp))

    def test_worker_tears_down_temp_vault_and_leaves_fixture_untouched(self) -> None:
        from factory.compiler import compile_micropack
        from factory.worker import run_micropack

        before = {
            p.relative_to(FIXTURE_VAULT).as_posix(): p.read_text(encoding="utf-8")
            for p in FIXTURE_VAULT.rglob("*.md")
        }
        sheet = json.loads((QUEUE_DIR / "T-WIKI-OS.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            pack = compile_micropack(sheet, Path(tmp) / "packs")
            result = run_micropack(pack, FIXTURE_VAULT)
        self.assertTrue(result["torn_down"])
        self.assertFalse(Path(result["temp_dir"]).exists())
        self.assertTrue(result["diff"])
        after_fixture = {
            p.relative_to(FIXTURE_VAULT).as_posix(): p.read_text(encoding="utf-8")
            for p in FIXTURE_VAULT.rglob("*.md")
        }
        self.assertEqual(before, after_fixture)

    def test_blind_verifier_requires_n_ge_2_and_never_self_certifies(self) -> None:
        from factory.verifier import verify_blind

        before = {"Index.md": "---\ntype: index\n---\n# Index\n\n[[Missing]]\n"}
        after = {"Index.md": "---\ntype: index\n---\n# Index\n\n[[Healthy]]\n", "Healthy.md": "---\ntype: note\n---\n# Healthy\n"}
        denied = verify_blind(
            runs=[{"before": before, "after": after}],
            builder_id="factory-builder",
            verifier_id="factory-blind-verifier",
        )
        self.assertEqual(denied["verdict"], "FAIL")
        self.assertEqual(denied["error"], "INSUFFICIENT_REPEAT_PARITY")
        self.assertEqual(denied["truth_status"], TRUTH_LINE)
        self.assertNotEqual(denied.get("status"), "COLLAPSED_S1_VERIFIED")

        self_ok = verify_blind(
            runs=[
                {"before": before, "after": after},
                {"before": before, "after": after},
            ],
            builder_id="same-agent",
            verifier_id="same-agent",
        )
        self.assertEqual(self_ok["verdict"], "FAIL")
        self.assertEqual(self_ok["error"], "S0_SELF_APPROVAL_REJECTED")
        self.assertEqual(self_ok["truth_status"], TRUTH_LINE)

        passed = verify_blind(
            runs=[
                {"before": before, "after": after},
                {"before": dict(before), "after": dict(after)},
            ],
            builder_id="factory-builder",
            verifier_id="factory-blind-verifier",
        )
        self.assertEqual(passed["verdict"], "PASS")
        self.assertGreater(passed["s1"], passed["s0"])
        self.assertGreaterEqual(passed["n_runs"], 2)
        self.assertEqual(passed["truth_status"], TRUTH_LINE)
        self.assertNotIn("builder_claim", passed)

    def test_full_night_runs_offline_and_emits_digest(self) -> None:
        from factory.night import run_night

        def _blocked(*_a, **_k):
            raise AssertionError("sandbox factory must not open network sockets")

        with mock.patch.object(socket, "socket", side_effect=_blocked):
            with mock.patch.object(socket, "create_connection", side_effect=_blocked):
                report = run_night(queue_dir=QUEUE_DIR, vault_dir=FIXTURE_VAULT, k_select=3)

        digest = report["digest"]
        self.assertIn("# Morning digest", digest)
        self.assertIn(TRUTH_LINE, digest)
        self.assertNotIn(FORBIDDEN_PHRASE, digest)
        self.assertEqual(report["tickets_queued"], 6)
        self.assertGreaterEqual(report["tickets_rejected"], 1)
        self.assertEqual(report["tickets_selected"], 3)
        self.assertEqual(
            report["tickets_passed"] + report["tickets_failed"],
            report["tickets_selected"],
        )
        self.assertGreater(report["runtime_ms"], 0)
        self.assertIn("NOT CONNECTED", digest)
        for ticket_id in report["rejected_ids"]:
            self.assertIn(ticket_id, digest)

    def test_cli_night_writes_digest_and_exits_zero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "digest.md"
            proc = subprocess.run(
                [sys.executable, str(ROOT / "factory_sandbox.py"), "--night", "--out", str(out)],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                check=False,
                env={**os.environ, "PYTHONPATH": str(ROOT)},
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            text = out.read_text(encoding="utf-8")
            self.assertIn("# Morning digest", text)
            self.assertIn(TRUTH_LINE, text)
            self.assertIn("tickets queued:", text.lower())


if __name__ == "__main__":
    unittest.main()
