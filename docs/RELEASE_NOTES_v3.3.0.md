# Pstack v3.3.0 - First Official OSS Release

`pstack-workflow` is a zero-dependency deterministic orchestration and 4-gate verification engine for coding agents (**Codex, Claude Code, OpenCode, Cursor, Antigravity, Pi, WorkBuddy**).

## What's Inside

- **Autonomous Pre-Flight Funnel (`/reframe` + `/sharpen`, `pstack auto`)**: L0/L1/L2 clarity triage runs before dispatch. The `pstack_triage` MCP tool exposes the same read-only check to MCP hosts.
- **External-Rule REVIEW Tier**: Verification gates can flag external-rule findings for review instead of a hard pass or fail.

- **Zero-Token Bilingual Repo-Map Router (`pstack route`)**: Ranks AST/regex symbols across `.py`, `.ts`, `.js`, `.go`, `.rs`, and `.sh` files for CJK and English tasks, paired with a vendor-neutral 5-role model matrix (`.agents/pstack/models.json`).
- **Parallel Git Worktree Swarm & Arena (`pstack swarm` / `pstack arena`)**: Runs concurrent or competing agent tasks in isolated `.agents/worktrees/<node_id>` sandboxes with `allowed_paths` locks, crash patch rollback, bounded `--max-rework`, and `git apply --3way` merges.
- **4-Gate Deterministic Verification (`pstack verify`)**:
  1. Handoff contract bounds & AST `#symbol` auto-heal
  2. Bilingual prose unslop & `[Builder Restate]` check
  3. Code slop & custom rules (`.agents/pstack/custom-code-rules.tsv`)
  4. Runtime `verify_cmd` execution with SHA256 `evidence-pack.md` + `--blind` verifier support + Git `pre-commit` anti-bypass hook
- **Zero-Dependency Stdio MCP Server (`pstack mcp`)**: Native JSON-RPC 2.0 stdio server exposing 6 tools (`pstack_triage`, `pstack_route`, `pstack_verify`, `pstack_swarm`, `pstack_arena`, `pstack_tree`).
- **OSS Governance & Packaging Baseline**: Added MIT `LICENSE`, `SECURITY.md`, `CONTRIBUTING.md`, GitHub Issue/PR templates, Python 3.10-3.13 CI matrix, and `pyproject.toml`.

## Quick Start

```bash
git clone https://github.com/AZEN-jc/pstack-workflow.git
cd pstack-workflow
bash scripts/bootstrap-repo.sh --global
pstack status
pstack test
pstack mcp --self-test
```
