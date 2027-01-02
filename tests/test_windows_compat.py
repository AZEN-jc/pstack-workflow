#!/usr/bin/env python3
"""Windows/PowerShell compatibility checks for pstack_pkg.cli.

Run targeted: python3 -m unittest tests.test_windows_compat -v
"""

import io
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from pstack_pkg import cli


class TestWindowsCompat(unittest.TestCase):
    def _run_main_no_bash(self, argv):
        err = io.StringIO()
        with (
            mock.patch.object(cli, "_find_bash", return_value=None),
            mock.patch.object(cli, "_resolve_pstack_home", return_value=REPO_ROOT),
            mock.patch.object(cli.subprocess, "call", return_value=0) as call,
            redirect_stderr(err),
        ):
            rc = cli.main(argv)
        return rc, call, err.getvalue()

    def test_route_verify_mcp_dispatch_without_bash(self):
        rc, call, err = self._run_main_no_bash(["route", "fix login timeout"])
        self.assertEqual(rc, 0)
        cmd = call.call_args.args[0]
        self.assertEqual(cmd[0], sys.executable)
        self.assertEqual(cmd[1], str(REPO_ROOT / "scripts" / "pstack_router.py"))
        self.assertEqual(cmd[2:], ["route", "fix login timeout"])
        self.assertNotIn("Traceback", err)

        rc, call, _ = self._run_main_no_bash(["verify"])
        self.assertEqual(rc, 0)
        cmd = call.call_args.args[0]
        self.assertEqual(cmd[1], str(REPO_ROOT / "scripts" / "pstack-verify.py"))
        self.assertEqual(cmd[2:], ["all"])

        rc, call, _ = self._run_main_no_bash(["verify", "handoff", "--fix"])
        self.assertEqual(rc, 0)
        self.assertEqual(call.call_args.args[0][2:], ["handoff", "--fix"])

        rc, call, _ = self._run_main_no_bash(["mcp", "--self-test"])
        self.assertEqual(rc, 0)
        cmd = call.call_args.args[0]
        self.assertEqual(cmd[1], str(REPO_ROOT / "scripts" / "pstack-mcp.py"))
        self.assertEqual(cmd[2:], ["--self-test"])

    def test_other_pure_python_defaults(self):
        rc, call, _ = self._run_main_no_bash(["log"])
        self.assertEqual(rc, 0)
        self.assertEqual(call.call_args.args[0][2:], ["list"])

        rc, call, _ = self._run_main_no_bash(["test", "-k", "x"])
        self.assertEqual(rc, 0)
        cmd = call.call_args.args[0]
        self.assertEqual(cmd[1:6], ["-m", "unittest", "discover", "-s", str(REPO_ROOT / "tests")])
        self.assertIn("-q", cmd)

        rc, call, _ = self._run_main_no_bash(["path"])
        self.assertEqual(rc, 0)
        self.assertEqual(call.call_args.args[0][2:], ["--print-paths"])

    def test_bash_only_subcommands_fail_clearly_without_bash(self):
        for argv in (["init"], ["status"], ["spawn", "codex"], []):
            with self.subTest(argv=argv):
                rc, call, err = self._run_main_no_bash(argv)
                self.assertEqual(rc, 127)
                call.assert_not_called()
                self.assertIn("requires bash", err)
                self.assertIn("PowerShell", err)
                self.assertNotIn("Traceback", err)

    def test_unknown_subcommand_without_bash_shows_usage(self):
        rc, call, err = self._run_main_no_bash(["nope"])
        self.assertEqual(rc, 2)
        call.assert_not_called()
        self.assertIn("Usage: pstack", err)
        self.assertNotIn("Traceback", err)

    def test_missing_home_and_missing_command_are_not_tracebacks(self):
        err = io.StringIO()
        with (
            mock.patch.object(
                cli, "_resolve_pstack_home", side_effect=FileNotFoundError("no scripts here")
            ),
            mock.patch.object(cli, "_find_bash", return_value=None),
            redirect_stderr(err),
        ):
            self.assertEqual(cli.main(["route", "x"]), 2)
            self.assertEqual(cli.main_mcp(["--self-test"]), 2)
        self.assertIn("no scripts here", err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())

        err = io.StringIO()
        with (
            mock.patch.object(cli, "_find_bash", return_value=None),
            mock.patch.object(cli, "_resolve_pstack_home", return_value=REPO_ROOT),
            mock.patch.object(
                cli.subprocess, "call", side_effect=FileNotFoundError(2, "missing", "bash")
            ),
            redirect_stderr(err),
        ):
            self.assertEqual(cli.main(["route", "x"]), 127)
        self.assertIn("command not found", err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())

    def test_posix_with_bash_keeps_bash_delegation(self):
        err = io.StringIO()
        with (
            mock.patch.object(cli, "_find_bash", return_value="/bin/bash"),
            mock.patch.object(cli, "_resolve_pstack_home", return_value=REPO_ROOT),
            mock.patch.object(cli, "_is_windows", return_value=False),
            mock.patch.object(cli.subprocess, "call", return_value=0) as call,
            redirect_stderr(err),
        ):
            self.assertEqual(cli.main(["route", "x"]), 0)
        cmd = call.call_args.args[0]
        self.assertEqual(cmd[:2], ["/bin/bash", str(REPO_ROOT / "scripts" / "pstack")])

    def test_windows_with_bash_still_uses_pure_python_for_route(self):
        err = io.StringIO()
        with (
            mock.patch.object(cli, "_find_bash", return_value=r"C:\Program Files\Git\bin\bash.exe"),
            mock.patch.object(cli, "_resolve_pstack_home", return_value=REPO_ROOT),
            mock.patch.object(cli, "_is_windows", return_value=True),
            mock.patch.object(cli.subprocess, "call", return_value=0) as call,
            redirect_stderr(err),
        ):
            self.assertEqual(cli.main(["route", "x"]), 0)
        cmd = call.call_args.args[0]
        self.assertEqual(cmd[0], sys.executable)
        self.assertTrue(cmd[1].endswith("pstack_router.py"))

    def test_find_bash_returns_none_on_windows_without_bash(self):
        with (
            mock.patch.object(cli.shutil, "which", return_value=None),
            mock.patch.object(cli.sys, "platform", "win32"),
        ):
            self.assertIsNone(cli._find_bash())
        with mock.patch.object(cli.shutil, "which", return_value=r"C:\Git\bash.exe"):
            self.assertEqual(cli._find_bash(), r"C:\Git\bash.exe")

    def test_main_mcp_dispatches_via_sys_executable(self):
        err = io.StringIO()
        with (
            mock.patch.object(cli, "_resolve_pstack_home", return_value=REPO_ROOT),
            mock.patch.object(cli.subprocess, "call", return_value=0) as call,
            redirect_stderr(err),
        ):
            self.assertEqual(cli.main_mcp(["--self-test"]), 0)
        cmd = call.call_args.args[0]
        self.assertEqual(cmd[0], sys.executable)
        self.assertEqual(cmd[1], str(REPO_ROOT / "scripts" / "pstack-mcp.py"))
        self.assertEqual(cmd[2:], ["--self-test"])

    def test_pure_python_scripts_exist(self):
        for subcmd, (script, _prefix) in cli.PURE_PYTHON_SUBCOMMANDS.items():
            if not script:
                continue
            with self.subTest(subcmd=subcmd):
                self.assertTrue((REPO_ROOT / "scripts" / script).is_file(), script)

    def test_docs_cover_windows_powershell(self):
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("Windows / PowerShell compatibility", readme)
        self.assertIn("pstack_pkg/cli.py", readme)
        self.assertIn("pstack route", readme)
        self.assertIn("pstack verify all", readme)
        self.assertIn("Git Bash", readme)
        self.assertIn("$env:PSTACK_HOME", readme)
        pyproject = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn("Operating System :: Microsoft :: Windows", pyproject)


if __name__ == "__main__":
    unittest.main()
