# Contributing to pstack-workflow

Thank you for your interest in contributing to `pstack-workflow`! We welcome bug reports, host adapters, language AST routing rules, verification rules, documentation improvements, and tests.

## Core Design Principles

1. **Zero external runtime dependencies**: Core scripts (`scripts/*.py`) rely strictly on the Python 3.10+ standard library so `pstack` stays portable across all 8 supported agent hosts.
2. **Deterministic verification first**: Changes should be backed by reproducible checks (`unittest`, `pstack mcp --self-test`, and `pstack verify all`).
3. **Cross-host compatibility**: Avoid breaking host adapters (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules/`, `adapters/opencode/commands/`).

## Local Development Setup

```bash
git clone https://github.com/AZEN-jc/pstack-workflow.git
cd pstack-workflow

# Option A: Global mount across local hosts
bash scripts/bootstrap-repo.sh --global

# Option B: Editable Python package install (for CLI / PyPI packaging testing)
pip install -e .
```

## Running Tests & Self-Checks

Before opening a Pull Request, run the full local verification suite:

```bash
# 1. Standard library unit test suite
python3 -m unittest discover -s tests -v

# 2. MCP JSON-RPC 2.0 stdio self-test
python3 scripts/pstack-mcp.py --self-test

# 3. 4-gate self-verification (when modifying handoffs/code/docs)
pstack verify all
```

## Pull Request Workflow

1. Fork the repository or create a feature branch from `main` (e.g., `feat/router-java-ast`, `fix/worktree-cleanup`).
2. Keep commits focused and use Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).
3. Ensure all checks in `.github/workflows/` pass.
4. Fill out the Pull Request template with reproduction steps or test output.

## Good First Contributions

Look for issues tagged `good first issue`, such as:
- Adding symbol extraction rules for additional languages in `scripts/pstack_router.py`.
- Expanding edge-case test coverage in `tests/test_pstack_harness.py`.
- Adding host integration guides and copy-paste MCP snippets for new coding agent clients.
