# Security Policy

## Supported Versions

| Version | Supported |
| ------- | --------- |
| 3.x     | Yes       |
| < 3.0   | No        |

## Security Scope

`pstack-workflow` orchestrates local coding agents across isolated Git worktrees and exposes a local stdio MCP server (`pstack mcp`). Security-relevant areas include:

- **Scope & Path Isolation**: `allowed_paths` enforcement in `scripts/pstack_scheduler.py` and ephemeral worktree containment under `.agents/worktrees/`.
- **Anti-Bypass Verification**: 4-gate verification (`scripts/pstack-verify.py`) and Git pre-commit hook enforcement (`scripts/pstack-hook.py`).
- **Command & Subprocess Handling**: Shell/CLI invocation boundaries in `scripts/pstack`, `scripts/ag-spawn.sh`, and `scripts/pstack-mcp.py`.
- **MCP Transport Boundary**: Local JSON-RPC 2.0 Stdio handling with zero external runtime dependencies.

## Reporting a Vulnerability

Please **do not** open a public GitHub Issue for suspected security vulnerabilities.

Instead, report vulnerabilities privately via one of the following channels:

1. **GitHub Security Advisories** (preferred): Use the "Report a vulnerability" button in the repository's **Security** tab.
2. **Email**: Send details to `azen07508@gmail.com` with the subject `[SECURITY] pstack-workflow: <short summary>`.

Please include:
- Affected script(s), version/commit SHA, and host environment (OS, Python version, Agent host).
- Minimal reproduction steps or proof-of-concept payload.
- Potential impact and any suggested mitigation.

### Response Timeline

- **Acknowledgment**: Within 72 hours.
- **Triage & Fix Plan**: Within 7 days for confirmed vulnerabilities.
- **Disclosure**: Coordinated release and credit in the GitHub Release Notes once a fix is published.
