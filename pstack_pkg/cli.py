"""Thin Python CLI shim for pipx/uvx distribution of pstack-workflow.

Windows/PowerShell: pure-Python subcommands (route, verify, mcp, tree, ...)
dispatch via ``sys.executable`` and need no bash. Bash-only subcommands
(init, status, spawn) require Git Bash or WSL and otherwise fail with a
short message instead of a traceback.
"""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import sys


PURE_PYTHON_SUBCOMMANDS: dict[str, tuple[str, tuple[str, ...]]] = {
    "path": ("pstack_resolver.py", ("--print-paths",)),
    "route": ("pstack_router.py", ("route",)),
    "run": ("pstack_router.py", ("run",)),
    "auto": ("pstack_router.py", ("auto",)),
    "swarm": ("pstack_scheduler.py", ("swarm",)),
    "arena": ("pstack_scheduler.py", ("arena",)),
    "resume": ("pstack_scheduler.py", ("resume",)),
    "tree": ("pstack_tree.py", ()),
    "hook": ("pstack-hook.py", ()),
    "mcp": ("pstack-mcp.py", ()),
    "verify": ("pstack-verify.py", ()),
    "correct": ("pstack-correct.py", ()),
    "pause": ("pstack-session.py", ("pause",)),
    "pickup": ("pstack-session.py", ("pickup",)),
    "onboard": ("pstack-onboard.py", ()),
    "export": ("pstack-verify.py", ("export",)),
    "update": ("pstack_update.py", ()),
    "check-update": ("pstack_update.py", ("--check",)),
    "log": ("log-decision.py", ()),
    "ban": ("pstack-verify.py", ("ban",)),
    "bench": ("pstack-bench.py", ()),
    "test": ("", ()),
}

BASH_ONLY_SUBCOMMANDS = {"init", "status", "--status", "spawn"}

USAGE = (
    "Usage: pstack <init|status|path|route|run|swarm|arena|resume|tree|hook|mcp|"
    "verify|test|bench|correct|pause|pickup|onboard|export|update|check-update|"
    "spawn|log|ban> [args...]"
)


def _is_windows() -> bool:
    return sys.platform.startswith("win")


def _find_bash() -> str | None:
    # Why: shutil.which honors PATHEXT on Windows; a hard-coded /bin/bash
    # fallback turned a missing bash into a subprocess traceback.
    found = shutil.which("bash")
    if found:
        return found
    if _is_windows():
        return None
    candidate = Path("/bin/bash")
    return str(candidate) if candidate.is_file() else None


def _bash_unavailable_message(subcmd: str) -> str:
    return (
        f"pstack: '{subcmd}' requires bash (scripts/bootstrap-repo.sh or "
        "scripts/ag-spawn.sh), which was not found on PATH. On "
        "Windows/PowerShell, install Git for Windows (Git Bash) or use WSL, "
        "or run a pure-Python command instead: pstack route ..., "
        "pstack verify all, pstack mcp --self-test. "
        "See the Windows/PowerShell section in README.md."
    )


def _build_pure_python_cmd(home: Path, subcmd: str, rest: list[str]) -> list[str] | None:
    if subcmd == "test":
        return [
            sys.executable,
            "-m",
            "unittest",
            "discover",
            "-s",
            str(home / "tests"),
            "-q",
            *rest,
        ]
    entry = PURE_PYTHON_SUBCOMMANDS.get(subcmd)
    if entry is None:
        return None
    script, prefix = entry
    if subcmd == "verify":
        mode = rest[0] if rest else "all"
        extra = rest[1:] if rest else []
        return [sys.executable, str(home / "scripts" / script), mode, *extra]
    if subcmd == "log":
        action = rest[0] if rest else "list"
        extra = rest[1:] if rest else []
        return [sys.executable, str(home / "scripts" / script), action, *extra]
    return [sys.executable, str(home / "scripts" / script), *prefix, *rest]


def _call(cmd: list[str], env: dict[str, str]) -> int:
    try:
        return subprocess.call(cmd, env=env)
    except FileNotFoundError as exc:
        detail = exc.filename or str(exc)
        print(f"pstack: command not found: {cmd[0]} ({detail})", file=sys.stderr)
        print(_bash_hint(cmd), file=sys.stderr)
        return 127
    except OSError as exc:
        print(f"pstack: failed to run {cmd[0]}: {exc}", file=sys.stderr)
        return 127


def _bash_hint(cmd: list[str]) -> str:
    if cmd and Path(cmd[0]).name in {"bash", "bash.exe"}:
        return (
            "pstack: install Git for Windows (Git Bash) or use WSL on "
            "Windows/PowerShell, or run a pure-Python command: "
            "pstack route ..., pstack verify all, pstack mcp --self-test."
        )
    return "pstack: check that Python and the pstack scripts are installed."


def _resolve_pstack_home() -> Path:
    env_home = os.environ.get("PSTACK_HOME")
    if env_home:
        candidate = Path(env_home).expanduser().resolve()
        if (candidate / "scripts" / "pstack").exists():
            return candidate

    bundled_runtime = Path(__file__).resolve().parent / "runtime"
    if (bundled_runtime / "scripts" / "pstack").exists():
        return bundled_runtime

    repo_root = Path(__file__).resolve().parent.parent
    if (repo_root / "scripts" / "pstack").exists():
        return repo_root

    global_anchor = Path.home() / ".config" / "pstack" / "home"
    if global_anchor.exists() and (global_anchor.resolve() / "scripts" / "pstack").exists():
        return global_anchor.resolve()

    raise FileNotFoundError(
        "Could not locate pstack scripts/. Reinstall the package, set PSTACK_HOME, or run "
        "'bash scripts/bootstrap-repo.sh --global' from a pstack-workflow checkout "
        "(on Windows/PowerShell: $env:PSTACK_HOME='C:\\path\\to\\pstack-workflow')."
    )


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    subcmd = args[0] if args else "status"
    rest = args[1:] if args else []
    try:
        home = _resolve_pstack_home()
    except FileNotFoundError as exc:
        print(f"pstack: {exc}", file=sys.stderr)
        return 2
    env = {**os.environ, "PSTACK_HOME": str(home)}
    bash = _find_bash()
    if bash is not None and not _is_windows():
        return _call([bash, str(home / "scripts" / "pstack"), *args], env)
    if subcmd in BASH_ONLY_SUBCOMMANDS:
        if bash is None:
            print(_bash_unavailable_message(subcmd), file=sys.stderr)
            return 127
        return _call([bash, str(home / "scripts" / "pstack"), *args], env)
    cmd = _build_pure_python_cmd(home, subcmd, rest)
    if cmd is None:
        print(USAGE, file=sys.stderr)
        return 2
    return _call(cmd, env)


def main_mcp(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    try:
        home = _resolve_pstack_home()
    except FileNotFoundError as exc:
        print(f"pstack-mcp: {exc}", file=sys.stderr)
        return 2
    cmd = [sys.executable, str(home / "scripts" / "pstack-mcp.py"), *args]
    env = {**os.environ, "PSTACK_HOME": str(home)}
    return _call(cmd, env)


if __name__ == "__main__":
    raise SystemExit(main())
