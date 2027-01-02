#!/usr/bin/env bash
# Record the terminal demo into docs/demo.cast and docs/demo.svg.
# Why: runs route, swarm --dry-run, and verify all in a clean clone with paths stripped.
# Usage: pip install asciinema && ./scripts/record-demo.sh [output-cast] [output-svg]
set -euo pipefail

SCRIPT_DIR="$(python3 -c 'import os,sys; print(os.path.dirname(os.path.realpath(sys.argv[1])))' "${BASH_SOURCE[0]}")"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"
OUT_CAST="${1:-$REPO_ROOT/docs/demo.cast}"
OUT_SVG="${2:-$REPO_ROOT/docs/demo.svg}"
COLS="${DEMO_COLS:-100}"
ROWS="${DEMO_ROWS:-32}"

if ! command -v asciinema >/dev/null 2>&1; then
  echo "asciinema not found. Install it with: pip install asciinema" >&2
  exit 1
fi

WORK_PARENT="$(mktemp -d)"
CLONE="$WORK_PARENT/pstack-workflow"
trap 'rm -rf "$WORK_PARENT"' EXIT

# Clean clone, so the demo never touches the working tree it was launched from.
git clone --quiet "$REPO_ROOT" "$CLONE"

SESSION="$WORK_PARENT/demo-session.sh"
cat > "$SESSION" <<EOF
#!/usr/bin/env bash
export PSTACK_SKIP_AUTO_SYNC=1
cd "$CLONE" || exit 1
sleep 1
printf '\$ ./scripts/pstack route "fix router dry-run output"\n'
./scripts/pstack route "fix router dry-run output"
sleep 2
printf '\n\$ ./scripts/pstack swarm --dry-run\n'
./scripts/pstack swarm --dry-run
sleep 2
printf '\n\$ ./scripts/pstack verify all\n'
./scripts/pstack verify all
sleep 1
printf '\n\$ '
EOF
chmod +x "$SESSION"

mkdir -p "$(dirname "$OUT_CAST")"
asciinema rec --overwrite --quiet \
  --cols "$COLS" --rows "$ROWS" \
  --title "pstack route -> swarm --dry-run -> verify all" \
  --command "bash $SESSION" "$OUT_CAST"

# Strip every absolute path from the cast. The clone lives under a temp dir
# and the repo root under the operator home dir, neither may leak.
python3 - "$OUT_CAST" "$OUT_SVG" "$CLONE" "$WORK_PARENT" "$REPO_ROOT" "$HOME" "$COLS" "$ROWS" <<'PYEOF'
import json
import sys
import xml.sax.saxutils as saxutils
from pathlib import Path

cast_path, svg_path = Path(sys.argv[1]), Path(sys.argv[2])
replacements = [(p, "pstack-workflow") for p in sys.argv[3:6] if p]
replacements.append((sys.argv[6], "~"))
cols, rows = int(sys.argv[7]), int(sys.argv[8])

lines = cast_path.read_text(encoding="utf-8").splitlines()
header = json.loads(lines[0]) if lines else {}
header.pop("timestamp", None)
header["env"] = {"SHELL": "/bin/bash", "TERM": "xterm-256color"}
clean_lines = [json.dumps(header, ensure_ascii=False)]
screen_text = ""
for line in lines[1:]:
    for needle, repl in replacements:
        line = line.replace(needle, repl)
    clean_lines.append(line)
    try:
        event = json.loads(line)
    except json.JSONDecodeError:
        continue
    if event[1] == "o":
        screen_text += event[2]
cast_path.write_text("\n".join(clean_lines) + "\n", encoding="utf-8")

# Static SVG snapshot of the full transcript, for README embedding on GitHub.
visible = [ln.rstrip() for ln in screen_text.replace("\r\n", "\n").split("\n")]
for needle, repl in replacements:
    visible = [ln.replace(needle, repl) for ln in visible]
wrapped: list[str] = []
for ln in visible:
    wrapped.extend(ln[i:i + cols] for i in range(0, max(len(ln), 1), cols))
visible = [ln for ln in wrapped if ln.strip()]
char_w, line_h, pad = 8.4, 19, 16
width = int(cols * char_w + pad * 2)
height = int(len(visible) * line_h + pad * 2)
texts = "\n".join(
    f'<text x="{pad}" y="{pad + (i + 1) * line_h - 5}">'
    f"{saxutils.escape(ln) or ' '}</text>"
    for i, ln in enumerate(visible)
)
svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
    f'viewBox="0 0 {width} {height}" font-family="monospace" font-size="14">'
    f'<rect width="{width}" height="{height}" rx="8" fill="#0d1117"/>'
    f'<g fill="#e6edf3">{texts}</g></svg>\n'
)
Path(svg_path).parent.mkdir(parents=True, exist_ok=True)
Path(svg_path).write_text(svg, encoding="utf-8")
PYEOF

echo "Wrote $OUT_CAST"
echo "Wrote $OUT_SVG"
