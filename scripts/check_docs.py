"""Validate repository structure, SKILL.md metadata, Markdown links, and privacy hygiene."""

from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = {
    "LICENSE",
    "README.md",
    "README.zh-CN.md",
    "SKILL.md",
    "SECURITY.md",
    "CONTRIBUTING.md",
    "references/agent-decrypt-guide.md",
    "references/database-schema.md",
    "scripts/check_docs.py",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/ISSUE_TEMPLATE/bug_report.yml",
    ".github/ISSUE_TEMPLATE/feature_request.yml",
    ".github/workflows/ci.yml",
}

PRIVATE_PATTERNS = [
    r"/(?:Users|home)/[A-Za-z0-9_.-]+/",
    r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
    r"\bgh[pousr]_[A-Za-z0-9]{20,}",
    r"\bgithub_pat_[A-Za-z0-9_]{20,}",
    r"\bsk-[A-Za-z0-9_-]{20,}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def check() -> None:
    for name in sorted(REQUIRED_FILES):
        path = ROOT / name
        require(path.is_file() and not path.is_symlink(), f"{name}: missing or symlinked file")
        require(path.resolve().is_relative_to(ROOT), f"{name}: path escapes repository")

    skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    header = re.match(r"\A---\n(.*?)\n---\n", skill_text, re.S)
    require(header is not None, "SKILL.md: missing YAML frontmatter")
    fields = dict(re.findall(r"^([a-z-]+): (.+)$", header.group(1), re.M))
    require(fields.get("name") == "wechat-exporter", "SKILL.md: name must be 'wechat-exporter'")
    require(0 < len(fields.get("description", "")) <= 1024, "SKILL.md: invalid description")

    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    require("MIT License" in license_text, "LICENSE: missing MIT License header")

    tracked = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "--cached", "--others", "--exclude-standard"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.splitlines()

    links = 0
    checked_files = 0
    for rel in sorted(set(tracked) | REQUIRED_FILES):
        path = ROOT / rel
        if not path.is_file():
            continue
        checked_files += 1
        content = path.read_text(encoding="utf-8")
        require(content.endswith("\n"), f"{rel}: missing trailing newline")
        for pattern in PRIVATE_PATTERNS:
            require(not re.search(pattern, content), f"{rel}: potential private data matched pattern {pattern}")
        if path.suffix != ".md":
            continue
        require(
            sum(1 for line in content.splitlines() if line.startswith("```")) % 2 == 0,
            f"{rel}: unpaired fenced code block",
        )
        for target in re.findall(r"\]\(([^)]+)\)", content):
            if target.startswith(("https://", "http://", "#")):
                continue
            dest = (path.parent / target.split("#", 1)[0]).resolve()
            require(dest.is_relative_to(ROOT) and dest.is_file(), f"{rel}: broken local link -> {target}")
            links += 1

    print(f"PASS: {checked_files} files, {links} local Markdown links checked; frontmatter and privacy heuristics OK.")


if __name__ == "__main__":
    try:
        check()
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
