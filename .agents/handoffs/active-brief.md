---
task_id: "task-20261213-090705"
role: "builder"
target_agent: "antigravity"
playbook: ".agents/pstack/playbooks/bug-fix.md"
required_principles:
  - ".agents/pstack/principles/prove-it-works.md"
  - ".agents/pstack/principles/no-comments.md"
  - ".agents/pstack/principles/unslop-zh-en.md"
verify_cmd: "python3 -m unittest discover -s tests -q && python3 scripts/verify-handoff.py && python3 scripts/verify-code-slop.py scripts"
allowed_paths:
  - ".agents/*"
  - "scripts/*"
  - "tests/*"
model_tier: "fast_tier"
---

## 1. User Goal (Restated)
修复状态机超时异常

## 2. Consolidated Directives (History & Delta)
- [Auto-Routed] Intent classified as `bug-fix` (simple).
- [Model Matrix] Assigned role `builder` routed to `fast_tier` (`gemini-3.8-flash-high`).
- [Scope Guard] Restricted to allowed paths whitelist.

## 3. Evidence Pointers (Read-Only Context)
- `scripts/pstack_session.py:76-109#read_last_spawn_status`
- `tests/test_pstack_harness.py:288-303#TestPstackHarness.test_session_snapshot_budget_and_crash_log`
- `scripts/ag-spawn.sh:248-332#run_with_timeout_and_log`
- `tests/test_pstack_harness.py:1165-1333#TestPstackHarness.test_mcp_server_jsonrpc_protocol`
- `scripts/pstack_mcp.py:470-529#run_self_test`
- `scripts/pstack_session.py:112-147#generate_snapshot`

## 4. Deliverable Contract
1. Complete implementation meeting the restated user goal.
2. Comply strictly with `allowed_paths` whitelist.
3. Pass deterministic verification command: `python3 -m unittest discover -s tests -q && python3 scripts/verify-handoff.py && python3 scripts/verify-code-slop.py scripts`.
