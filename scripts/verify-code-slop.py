#!/usr/bin/env python3
"""
pstack Comment Sicko & Code Anti-Slop Verification Harness
Usage: python3 scripts/verify-code-slop.py <file_or_dir ...>
"""
import re
import sys
from pathlib import Path

from pstack_resolver import get_pstack_home, get_workspace_root

CODE_EXTENSIONS = {".py", ".sh", ".js", ".ts", ".tsx", ".go", ".rs", ".java", ".kt"}

SKIP_DIRS = {
    ".git", ".venv", "venv", "node_modules", "dist", "build", "coverage",
    "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache",
    "site-packages", ".next",
}

SLOP_COMMENT_PATTERNS = [
    r"^\s*(?:#|//)\s*(?:validate|check|verify)\s+(?:the\s+)?(?:input|args|arguments|parameters)\b",
    r"^\s*(?:#|//)\s*(?:initialize|init|set\s+up|define)\s+(?:the\s+)?(?:variables?|state|config|logger)\b",
    r"^\s*(?:#|//)\s*(?:loop|iterate)\s+(?:through|over)\b",
    r"^\s*(?:#|//)\s*return\s+(?:the\s+)?(?:result|output|value|response)\b",
    r"^\s*(?:#|//)\s*here\s+we\b",
    r"^\s*(?:#|//)\s*this\s+(?:function|method|class|script)\s+(?:is\s+used\s+to|handles|does)\b",
    r"^\s*(?:#|//)\s*(?:辅助函数|初始化变量|遍历列表|返回结果|检查输入参数)\b",
    r"^\s*(?:#|//)\s*TODO:\s*(?:implement|fix\s+later|add\s+logic)\b",
]

SWALLOWED_EXCEPTION_PATTERNS = [
    (r"except\s*(?:Exception|BaseException)?\s*:\s*\n\s*pass\b", "检测到空 `except: pass` 静默吞异常"),
    (r"catch\s*\([^)]*\)\s*\{\s*\}", "检测到空 `catch {}` 静默吞异常"),
]


def load_custom_code_rules(workspace_root: Path) -> list[tuple[str, str, str]]:
    roots = [get_pstack_home()]
    if workspace_root not in roots:
        roots.append(workspace_root)

    rules: list[tuple[str, str, str]] = []
    seen_ids: set[str] = set()
    for root in roots:
        tsv_file = root / ".agents" / "pstack" / "custom-code-rules.tsv"
        if not tsv_file.exists():
            continue
        for idx, line in enumerate(tsv_file.read_text(encoding="utf-8").splitlines()):
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or (idx == 0 and stripped.startswith("rule_id\t")):
                continue
            parts = stripped.split("\t")
            if len(parts) < 3:
                continue
            rule_id, pattern, reason = parts[0].strip(), parts[1].strip(), parts[2].strip()
            if rule_id and pattern and rule_id not in seen_ids:
                seen_ids.add(rule_id)
                rules.append((rule_id, pattern, reason))
    return rules


def _git_listed_files(directory: Path) -> list[Path] | None:
    import subprocess

    proc = subprocess.run(
        ["git", "-C", str(directory), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        capture_output=True,
    )
    if proc.returncode != 0:
        # Inside a git repo a failed listing must fail loudly, not be
        # mistaken for "no files to check". Outside one, signal fallback.
        probe = subprocess.run(
            ["git", "-C", str(directory), "rev-parse", "--is-inside-work-tree"],
            capture_output=True,
        )
        if probe.returncode == 0 and probe.stdout.strip() == b"true":
            raise RuntimeError(
                f"git ls-files failed in {directory}: {proc.stderr.decode(errors='replace').strip()}"
            )
        return None
    return [directory / entry for entry in proc.stdout.decode("utf-8", errors="surrogateescape").split("\0") if entry]


def collect_files(targets: list[str]) -> list[Path]:
    files: list[Path] = []
    seen: set[Path] = set()
    for raw in targets:
        p = Path(raw)
        if p.is_file() and p.suffix in CODE_EXTENSIONS:
            resolved = p.resolve()
            if resolved not in seen:
                seen.add(resolved)
                files.append(p)
        elif p.is_dir():
            # Inside a git repo, only consider tracked files and untracked
            # files that are not gitignored. This keeps vendored/ignored
            # experiment copies out while never dropping tracked files that
            # later matched an ignore rule.
            listed = _git_listed_files(p)
            if listed is not None:
                candidates = listed
            else:
                # Non-git directory: plain recursive scan.
                candidates = sorted(p.rglob("*"))
            for sub in candidates:
                if sub.suffix not in CODE_EXTENSIONS:
                    continue
                # SKIP_DIRS applies to path segments relative to the target dir.
                try:
                    rel_parts = sub.relative_to(p).parts
                except ValueError:
                    rel_parts = sub.parts
                if SKIP_DIRS.intersection(rel_parts):
                    continue
                if not sub.is_file():
                    continue
                resolved = sub.resolve()
                if resolved not in seen:
                    seen.add(resolved)
                    files.append(sub)
    return files


EXTERNAL_RULE_TAG_RE = re.compile(
    r"^\s*(?:#|//)\s*(?:External-Rule|Platform-Quirk|Protocol-Constraint)\s*:",
    re.IGNORECASE,
)
VERIFIED_WHY_TAG_RE = re.compile(r"\b(?:Why|Ref)\s*:|https?://|\bRFC\s*\d+\b", re.IGNORECASE)


def analyze_file(filepath: Path, custom_rules: list[tuple[str, str, str]]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    review_notices: list[str] = []
    text = filepath.read_text(encoding="utf-8")
    lines = text.splitlines()

    consecutive_comments = 0
    block_has_why_tag = False

    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if idx == 1 and stripped.startswith("#!"):
            continue

        is_external_rule = bool(EXTERNAL_RULE_TAG_RE.search(line))
        if is_external_rule:
            block_has_why_tag = True
            review_notices.append(
                f"{filepath.name}:{idx} [REVIEW: External Rule]: 保留外部约束注释待人工/Verifier 复核 -> `{stripped[:60]}`"
            )
            consecutive_comments += 1
            continue

        for pat in SLOP_COMMENT_PATTERNS:
            if re.search(pat, line, re.IGNORECASE):
                errors.append(
                    f"{filepath.name}:{idx} [Comment Sicko]: 检测到复述代码行为的 AI 废话注释 -> `{stripped[:50]}`"
                )

        for rule_id, pat, reason in custom_rules:
            if re.search(pat, line):
                errors.append(
                    f"{filepath.name}:{idx} [Custom Rule:{rule_id}]: {reason} -> `{stripped[:50]}`"
                )

        is_comment = stripped.startswith("#") or stripped.startswith("//")
        if is_comment:
            consecutive_comments += 1
            if VERIFIED_WHY_TAG_RE.search(stripped) or re.search(r"\bConstraint\s*:", stripped):
                block_has_why_tag = True
                if re.search(r"\bConstraint\s*:", stripped) and not VERIFIED_WHY_TAG_RE.search(stripped):
                    review_notices.append(
                        f"{filepath.name}:{idx} [REVIEW: External Rule]: `Constraint:` 未附外部链接/RFC，请确认是否可转为代码断言 -> `{stripped[:60]}`"
                    )
            if consecutive_comments > 4 and not block_has_why_tag:
                errors.append(
                    f"{filepath.name}:{idx} [Comment Bloat]: 连续超过 4 行注释且未标注 `Why:` 或 `External-Rule:`，请改为代码断言或提取函数。"
                )
        else:
            consecutive_comments = 0
            block_has_why_tag = False

    for pat, msg in SWALLOWED_EXCEPTION_PATTERNS:
        if re.search(pat, text):
            errors.append(f"{filepath.name} [Swallowed Exception]: {msg}")

    return errors, review_notices


def check_file(filepath: Path, custom_rules: list[tuple[str, str, str]]) -> list[str]:
    errors, _ = analyze_file(filepath, custom_rules)
    return errors


def main() -> int:
    targets = sys.argv[1:] if len(sys.argv) > 1 else ["scripts"]
    files = collect_files(targets)
    if not files:
        print("[FAIL] No matching code files found to check.")
        return 1

    workspace_root = get_workspace_root(files[0])
    custom_rules = load_custom_code_rules(workspace_root)

    all_errors: list[str] = []
    all_reviews: list[str] = []
    for f in files:
        errs, reviews = analyze_file(f, custom_rules)
        all_errors.extend(errs)
        all_reviews.extend(reviews)

    print("=" * 68)
    print(f"PSTACK COMMENT SICKO & CODE SLOP HARNESS ({len(files)} files, {len(custom_rules)} custom rules)")
    print("=" * 68)
    if all_reviews:
        print(f"REVIEW ADVISORIES ({len(all_reviews)} non-blocking external-rule keeps):")
        for note in all_reviews:
            print(f"  ! {note}")
        print("-" * 68)
    if not all_errors:
        print("STATUS : ALL CHECKS GREEN (0 redundant comments, swallowed exceptions, or custom rule hits)")
        print("=" * 68)
        return 0

    print(f"STATUS : FAILED ({len(all_errors)} violations found)")
    print("-" * 68)
    for err in all_errors:
        print(f"  x {err}")
    print("=" * 68)
    return 1


if __name__ == "__main__":
    sys.exit(main())
