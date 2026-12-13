"""Bundle the pstack runtime trees into the wheel under pstack_pkg/runtime."""

import shutil
from pathlib import Path

from setuptools import setup
from setuptools.command.build_py import build_py

RUNTIME_DIRS = ("scripts", ".agents", "adapters", "tests", "benchmarks", ".cursor")
RUNTIME_FILES = ("AGENTS.md", "CLAUDE.md", "README.md", "README_ZH.md", "LICENSE")


class BuildPyWithRuntime(build_py):
    def run(self):
        super().run()
        root = Path(__file__).resolve().parent
        runtime = Path(self.build_lib) / "pstack_pkg" / "runtime"
        ignore = shutil.ignore_patterns("__pycache__", "*.pyc", "worktrees")
        for name in RUNTIME_DIRS:
            source = root / name
            if source.is_dir():
                shutil.copytree(source, runtime / name, dirs_exist_ok=True, ignore=ignore)
        runtime.mkdir(parents=True, exist_ok=True)
        for name in RUNTIME_FILES:
            source = root / name
            if source.is_file():
                shutil.copy2(source, runtime / name)


setup(cmdclass={"build_py": BuildPyWithRuntime})
