#!/usr/bin/env python3
"""vulbox-src-hunter 冒烟测试：仅用标准库，不碰真实台账。"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"


class ScriptSmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="vulbox-src-hunter-test-"))
        cls.env = os.environ.copy()
        cls.env["VULBOX_DATA_DIR"] = str(cls.tmp)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_script(self, filename, args=None, stdin=None):
        cmd = [sys.executable, str(SCRIPTS / filename)] + [str(a) for a in (args or [])]
        return subprocess.run(
            cmd,
            input=stdin,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=self.env,
            timeout=30,
        )

    def test_ledger_check_add_check(self):
        first = self.run_script("ledger.py", ["check", "示例科技"])
        self.assertEqual(first.returncode, 0, first.stderr)

        added = self.run_script("ledger.py", [
            "add", "--vendor", "示例科技", "--uid", "123456",
            "--domain", "example.com", "--dir", "example.com",
            "--verdict", "ZERO", "--severity", "无", "--note", "smoke test",
        ])
        self.assertEqual(added.returncode, 0, added.stderr)
        self.assertTrue((self.tmp / "ledger.jsonl").exists())

        second = self.run_script("ledger.py", ["check", "示例科技"])
        self.assertEqual(second.returncode, 3, second.stderr)
        self.assertIn("已挖过", second.stdout)

    def test_vb_claim_status_done(self):
        claim = self.run_script("vb.py", ["示例科技"])
        self.assertEqual(claim.returncode, 0, claim.stderr)

        status = self.run_script("vb.py", ["-status"])
        self.assertEqual(status.returncode, 0, status.stderr)
        self.assertIn("示例科技", status.stdout)

        done = self.run_script("vb.py", ["-done", "示例科技"])
        self.assertEqual(done.returncode, 0, done.stderr)

        empty = self.run_script("vb.py", ["-status"])
        self.assertIn("没有开工锁", empty.stdout)

    def test_mcp_protocol(self):
        messages = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
                "name": "ledger_stats", "arguments": {},
            }},
        ]
        stdin = "\n".join(json.dumps(m, ensure_ascii=False) for m in messages) + "\n"
        proc = self.run_script("mcp_server.py", stdin=stdin)
        self.assertEqual(proc.returncode, 0, proc.stderr)

        responses = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
        self.assertEqual(len(responses), 3)
        self.assertEqual(responses[0]["result"]["serverInfo"]["name"], "vulbox-src-hunter")
        self.assertEqual(len(responses[1]["result"]["tools"]), 5)
        self.assertIn("台账共", responses[2]["result"]["content"][0]["text"])

    def test_skill_metadata(self):
        content = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(content.startswith("---\n"))
        frontmatter = content.split("---", 2)[1]
        self.assertIn("name: vulbox-src-hunter", frontmatter)
        self.assertIn("description:", frontmatter)
        self.assertIn("version: 1.1.0", frontmatter)


if __name__ == "__main__":
    unittest.main()
