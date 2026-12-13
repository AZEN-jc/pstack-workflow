# pstack-workflow OSS 落地执行手册（按顺序执行）

本手册将清单中的「仓库规范 → 打包分发 → 生态推广」拆为可直接复制执行的命令与文案。

---

## 第一步：通过规范 PR 合入开源治理文件并发布 `v3.3.0`

在本地 `pstack-workflow` 仓库根目录解压本压缩包后执行：

```bash
# 1. 创建规范特性分支（不要直接推 main，留出公开 PR 记录）
git checkout -b chore/oss-governance-and-packaging

# 2. 运行全量自检
python3 -m unittest discover -s tests -v
python3 scripts/pstack-mcp.py --self-test

# 3. 提交并推送分支
git add LICENSE SECURITY.md CONTRIBUTING.md CHANGELOG.md pyproject.toml         pstack_pkg/ .github/ docs/RELEASE_NOTES_v3.3.0.md docs/OSS_LAUNCH_KIT.md
git commit -m "chore(oss): add MIT license, security policy, CI matrix, and packaging baseline"
git push -u origin chore/oss-governance-and-packaging

# 4. 用 GitHub CLI 创建并合入 PR（等 CI 绿灯后 merge）
gh pr create --title "chore(oss): add MIT license, governance docs, CI, and packaging baseline"              --body "Establishes MIT licensing, SECURITY.md, CONTRIBUTING.md, Issue/PR templates, Python 3.10-3.13 CI, and pyproject.toml."

# 5. 合入 main 后，打第一个语义化 Release
git checkout main && git pull
git tag -a v3.3.0 -m "Pstack v3.3.0 — First Official OSS Release"
git push origin v3.3.0
gh release create v3.3.0 --title "Pstack v3.3.0" --notes-file docs/RELEASE_NOTES_v3.3.0.md
```

> **提示**：检查仓库现有的 `.github/workflows/`，如果已有旧 CI 文件，可决定保留或将 `pstack-ci.yml (矩阵 job)` 合并进去，避免重复跑两套相同测试。

---

## 第二步：提交 MCP 目录（Glama / MCP Market / Smithery）

填写目录表单时可直接复用的核心元数据：

- **Server Name**: `pstack-workflow MCP Server`
- **Repository**: `https://github.com/AZEN-jc/pstack-workflow`
- **License**: `MIT`
- **Transport**: `stdio` (JSON-RPC 2.0, zero external Python dependencies)
- **Command**: `python3 scripts/pstack-mcp.py`（或全局挂载后的 `~/.local/bin/pstack-mcp`）
- **Exposed Tools (6)**:
  0. `pstack_triage` — Read-only L0/L1/L2 clarity triage and Repo-Map pointer discovery
  1. `pstack_route` — Zero-token bilingual Repo-Map symbol routing
  2. `pstack_verify` — 4-gate deterministic verification & evidence pack check
  3. `pstack_swarm` — Parallel Git worktree swarm orchestration
  4. `pstack_arena` — Competing candidate agent execution in isolated worktrees
  5. `pstack_tree` — Worktree & DAG state inspection

### 贴进 README 的一键 MCP 配置片段（Codex / Claude Code / Cursor）

```json
{
  "mcpServers": {
    "pstack": {
      "command": "pstack-mcp",
      "args": []
    }
  }
}
```

---

## 第三步：用 `gh issue create` 挂出 5 个 `good first issue`

先在 GitHub 建好 `good first issue` 标签，再运行以下命令发布首批对外贡献入口：

```bash
gh issue create --label "good first issue,enhancement"   --title "Add Java / Kotlin AST & regex symbol extraction to pstack_router.py"   --body "Extend the zero-token Repo-Map router in scripts/pstack_router.py to rank Java (.java) and Kotlin (.kt) classes/methods, with unit tests in tests/test_pstack_harness.py."

gh issue create --label "good first issue,enhancement"   --title "Add Windows / PowerShell compatibility check for pstack_pkg/cli.py"   --body "Document or support running core Python subcommands cleanly on Windows without requiring bash for pure-Python commands (route, verify, mcp)."

gh issue create --label "good first issue,documentation"   --title "Add 60-second Asciinema terminal demo to README.md"   --body "Record a short reproducible terminal session showing pstack route -> pstack swarm --dry-run -> pstack verify all and embed it at the top of README.md."

gh issue create --label "good first issue,enhancement"   --title "Add Cline / Windsurf host skill mount adapter to bootstrap-repo.sh"   --body "Extend scripts/bootstrap-repo.sh to detect and mount pstack skills for Cline or Windsurf while preserving existing 8-host compatibility."

gh issue create --label "good first issue,testing"   --title "Expand edge-case tests for allowed_paths lock and 3-way merge rollback"   --body "Add regression tests in tests/test_pstack_harness.py covering path traversal attempts outside allowed_paths and crash rollback recovery."
```

---

## 第四步：技术向英文社区发布草稿（Show HN / Reddit）

> **发布前必做**：把下文中 Tier 0 + Tier 1 pointer handoff cuts the initial payload from ~19,804 to ~1,496 estimated tokens (-92.4%) [Offline-Measured]; the 12-case adversarial mutation suite is intercepted 12/12 [Sim-Verified]; in the seeded A/B/C/D sandbox suite (seed 42), Pstack groups pass 4/4 gates at 100% task success while native groups pass 0/4 [Sim-Verified]. Full method and raw tables: `benchmarks/latest-report.md` and `benchmarks/latest-metrics.json` (report version 3.0, reproducible with `pstack bench`). 替换为你 `benchmarks/latest-report.md` 里真实跑出的数字，确保 100% 实证可复现。

### Show HN / `r/ClaudeAI` / `r/ChatGPTCoding` 草稿

**Title**:
`Show HN: Pstack – Zero-dependency Git worktree swarm & 4-gate verification engine for coding agents (Codex, Claude Code, OpenCode)`

**Body**:
> I built **pstack-workflow** (`https://github.com/AZEN-jc/pstack-workflow`, MIT, Python stdlib only) to solve two recurring failure modes when running coding agents (Codex, Claude Code, OpenCode, Cursor, Pi) on real repos:
>
> 1. **Context bloat & wrong-file edits**: Instead of burning tokens letting an agent grep blindly, `pstack route` builds a 0-token bilingual (CJK/English) AST/regex Repo-Map across 7 languages and hands off ranked `#symbol` pointers.
> 2. **Parallel agent collisions & unverified slop**: `pstack swarm` and `pstack arena` run concurrent or competing tasks inside ephemeral Git worktrees (`.agents/worktrees/<node_id>`) with `allowed_paths` scope locks, crash patch rollback, and `git apply --3way` merges.
>
> Before anything can merge (enforced physically via `pstack hook` pre-commit), `pstack verify` runs 4 deterministic gates:
> - **Gate 1 (Handoff)**: Contract bounds + AST `#symbol` auto-heal
> - **Gate 2 (Prose)**: Bilingual unslop rules
> - **Gate 3 (Code Slop)**: Custom TSV lint rules
> - **Gate 4 (Runtime)**: Executes `verify_cmd` and writes a SHA256 `evidence-pack.md`, with optional `--blind` verifier review and bounded `--max-rework`.
>
> It also ships a zero-dependency JSON-RPC 2.0 Stdio MCP server (`pstack mcp`) exposing `pstack_triage`, `pstack_route`, `pstack_verify`, `pstack_swarm`, `pstack_arena`, and `pstack_tree`.
>
> **Reproducible benchmark snapshot** (see `benchmarks/latest-report.md` in the repo):
> - Tier 0 + Tier 1 pointer handoff cuts the initial payload from ~19,804 to ~1,496 estimated tokens (-92.4%) [Offline-Measured]; the 12-case adversarial mutation suite is intercepted 12/12 [Sim-Verified]; in the seeded A/B/C/D sandbox suite (seed 42), Pstack groups pass 4/4 gates at 100% task success while native groups pass 0/4 [Sim-Verified]. Full method and raw tables: `benchmarks/latest-report.md` and `benchmarks/latest-metrics.json` (report version 3.0, reproducible with `pstack bench`).
>
> Would love feedback on the worktree isolation model, gate false positives, or additional language rules for the router!
