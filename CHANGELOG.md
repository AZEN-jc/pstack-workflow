# Changelog

All notable changes to `pstack-workflow` will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Java (`.java`) and Kotlin (`.kt`) Repo-Map symbol extraction: classes, interfaces, enums, records, objects, and functions/methods (including multi-line signatures, Java text blocks, and Kotlin expression bodies) are ranked as `file:start-end#symbol` pointers, with matching `#symbol` span verification in `verify-handoff.py`.

## [3.3.0] - 2026-12-13

### Added
- Standard open-source governance suite: `LICENSE` (MIT), `SECURITY.md`, `CONTRIBUTING.md`, GitHub Issue/PR templates, and multi-version Python CI matrix (3.10-3.13) merged into `pstack-ci.yml`.
- `pyproject.toml` and `pstack_pkg` CLI shims (`pstack`, `pstack-mcp`) for standard Python packaging (`pip install -e .` / `pipx` / PyPI readiness).
- First official semantic release, covering the v3.3 multi-agent engine.
- Autonomous L0/L1/L2 pre-flight funnel (`/reframe` + `/sharpen`, `pstack auto`) with the `pstack_triage` MCP tool, bringing the MCP surface to 6 tools.
- External-Rule REVIEW tier in the verification gates.

### Highlights Included in v3.3
- **Bilingual Repo-Map Router (`pstack route` / `scripts/pstack_router.py`)**: Zero-token CJK/English AST & regex symbol ranking across 7 languages with a 5-role model matrix (`.agents/pstack/models.json`).
- **Parallel Git Worktree Scheduler (`pstack swarm` / `pstack arena`)**: Ephemeral worktree isolation under `.agents/worktrees/`, `allowed_paths` scope locks, crash rollback, and `git apply --3way` merging.
- **4-Gate Deterministic Verification (`pstack verify`)**: Handoff `#symbol` auto-heal, bilingual prose unslop, custom code slop rules, runtime `verify_cmd` SHA256 evidence packs, `--blind` verifier mode, and Git pre-commit hook enforcement (`pstack hook`).
- **Zero-Dependency Stdio MCP Server (`pstack mcp`)**: Exposes `pstack_triage`, `pstack_route`, `pstack_verify`, `pstack_swarm`, `pstack_arena`, and `pstack_tree` over JSON-RPC 2.0 Stdio.
- **8-Host Integration (`scripts/bootstrap-repo.sh`)**: Mounts skills and adapters for Antigravity, Claude Code, Codex, OpenCode, Cursor, WorkBuddy, Pi, and Universal pools.
