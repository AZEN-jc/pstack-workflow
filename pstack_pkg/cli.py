"""Thin Python CLI shim for pipx/uvx distribution of pstack-workflow."""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import sys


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
        "'bash scripts/bootstrap-repo.sh --global' from a pstack-workflow checkout."
    )


def main() -> int:
    home = _resolve_pstack_home()
    bash = shutil.which("bash") or "/bin/bash"
    cmd = [bash, str(home / "scripts" / "pstack"), *sys.argv[1:]]
    env = {**os.environ, "PSTACK_HOME": str(home)}
    return subprocess.call(cmd, env=env)


def main_mcp() -> int:
    home = _resolve_pstack_home()
    cmd = [sys.executable, str(home / "scripts" / "pstack-mcp.py"), *sys.argv[1:]]
    env = {**os.environ, "PSTACK_HOME": str(home)}
    return subprocess.call(cmd, env=env)


if __name__ == "__main__":
    raise SystemExit(main())
