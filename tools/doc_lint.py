#!/usr/bin/env python3
"""Structural lint for Daedalus documents.

Checks the mechanical rules of AGENTS.md so agents and humans do not have to
re-read them by hand. Judgment calls (source quality, claim accuracy) are out of
scope; the verify-doc skill covers those.

Usage:
  tools/doc_lint.py                 # lint every tracked document
  tools/doc_lint.py PATH...         # lint the given files or directories
  tools/doc_lint.py --changed       # lint documents changed since the merge base with main
  tools/doc_lint.py --stale [N]     # list the N least recently verified documents (default 10)
  tools/doc_lint.py --stale [N] --by oldest  # rank by each document's oldest source instead
  tools/doc_lint.py --changed --list  # print the selected files instead of linting them

Output: one finding per line, `path:line [rule] message`. Exit status is 1 when
any finding is reported, 0 otherwise. Requires only the Python 3.9+ standard
library and git.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

ROOT = Path(os.environ.get("DOC_LINT_ROOT") or Path(__file__).resolve().parent.parent).resolve()
CONTENT_DIRS = ("hardware", "software", "engineering", "foundations")
INDEXED_DIRS = CONTENT_DIRS + ("references",)

# AGENTS.md section 3. Each slot lists the English names that satisfy it.
ANALYSIS_SECTIONS = [
    ("Overview",),
    ("Methodology",),
    ("Findings",),
    ("Architecture",),
    ("Technical Details",),
    ("Security Considerations",),
    ("Conclusions",),
]
FOUNDATIONS_SECTIONS = [
    ("Overview",),
    ("Prerequisites",),
    ("Main Content",),
    ("Engineering Connections",),
    ("Applications within Daedalus",),
]
# engineering/ may replace Security Considerations with a domain section, e.g.
# "運用・安全考察 (Operational & Safety Considerations)".
ENGINEERING_SECURITY_SLOT = re.compile(r"考察|Safety|Reliability|Considerations")

H2 = re.compile(r"^## (?P<title>.+?)\s*$")
H2_FORMAT = re.compile(r"^## [^()]*[^\x00-\x7f][^()]* \((?P<en>[^()]+)\)(?:\s+—.*)?$")
FENCE = re.compile(r"^\s*(```|~~~)")
LINK = re.compile(r"(?<!!)\[[^\]]*\]\((?P<target>[^)\s]+)(?:\s+\"[^\"]*\")?\)|!\[[^\]]*\]\((?P<img>[^)\s]+)\)")
INLINE_CODE = re.compile(r"`[^`]*`")
URL = re.compile(r"https?://[^\s)>\]]+")
ACCESSED = re.compile(r"Accessed:\s*(?P<date>\d{4}-\d{2}-\d{2})")
ACCESSED_LABEL = re.compile(r"Accessed:(?!\s*\d{4}-\d{2}-\d{2})\s*(?P<raw>\S{0,20})")
# `Author, A. (Year). Title.` -- a publication, cited per the paper format.
PAPER_CITATION = re.compile(r"\(\d{4}[a-z]?(?:, [^)]*)?\)\.")
# A quoted 「TBD」 or "TODO" reports someone else's text, not an unfinished draft.
PLACEHOLDER = re.compile(r"(?<![「『\"'])\b(TODO|TBD|FIXME)\b(?![」』\"'])")
NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PAPER_HOSTS = ("doi.org/",)


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    rule: str
    message: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line} [{self.rule}] {self.message}"


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout


def tracked_markdown() -> list[str]:
    files = git("ls-files", "--cached", "--others", "--exclude-standard", "*.md").split()
    return sorted(f for f in files if f.split("/")[0] in INDEXED_DIRS and (ROOT / f).exists())


def changed_markdown(base: str) -> list[str]:
    merge_base = git("merge-base", "HEAD", base).strip()
    names = set(git("diff", "--name-only", merge_base, "--", "*.md").split())
    names |= set(git("ls-files", "--others", "--exclude-standard", "*.md").split())
    return sorted(f for f in names if f.split("/")[0] in INDEXED_DIRS and (ROOT / f).exists())


def is_document(path: str) -> bool:
    """An analysis or foundations document, as opposed to an index or reference note."""
    return path.split("/")[0] in CONTENT_DIRS and PurePosixPath(path).name != "README.md"


def prose_lines(text: str):
    """Yield (line_number, line) outside fenced code blocks, inline code stripped."""
    in_fence = False
    for number, line in enumerate(text.splitlines(), 1):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield number, INLINE_CODE.sub("", line)


def check_sections(path: str, text: str) -> list[Finding]:
    findings: list[Finding] = []
    headings = [(n, m.group("title")) for n, line in prose_lines(text) if (m := H2.match(line))]
    for number, title in headings:
        if not H2_FORMAT.match(f"## {title}"):
            findings.append(Finding(path, number, "sections", f"H2 is not `## 日本語 (English)`: {title}"))

    top = path.split("/")[0]
    template = FOUNDATIONS_SECTIONS if top == "foundations" else ANALYSIS_SECTIONS
    formatted = [(t, m.group("en")) for _, t in headings if (m := H2_FORMAT.match(f"## {t}"))]
    cursor = 0
    for slot in template:
        hit = None
        for i in range(cursor, len(formatted)):
            title, name = formatted[i]
            replaceable = top == "engineering" and slot == ("Security Considerations",)
            if name in slot or (replaceable and ENGINEERING_SECURITY_SLOT.search(title)):
                hit = i
                break
        if hit is None:
            findings.append(Finding(path, 1, "sections", f"missing or out of order: {slot[0]}"))
        else:
            cursor = hit + 1

    if not headings or not headings[-1][1].startswith("参考文献 (References)"):
        line = headings[-1][0] if headings else 1
        findings.append(Finding(path, line, "sections", "last H2 is not `## 参考文献 (References)`"))
    return findings


def check_links(path: str, text: str) -> list[Finding]:
    findings: list[Finding] = []
    base = (ROOT / path).parent
    for number, line in prose_lines(text):
        for m in LINK.finditer(line):
            target = m.group("target") or m.group("img")
            if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                continue
            relative = target.split("#", 1)[0].split("?", 1)[0]
            if relative and not (base / relative).exists():
                findings.append(Finding(path, number, "links", f"broken relative link: {target}"))
    return findings


def check_citations(path: str, text: str, today: dt.date) -> list[Finding]:
    findings: list[Finding] = []
    in_refs = False
    group_accessed = False  # a `**Group** — Accessed: ...` line dates the list below it
    for number, line in prose_lines(text):
        if H2.match(line):
            in_refs = line.startswith("## 参考文献")
        if line.startswith(("#", "**")):
            group_accessed = "Accessed:" in line
        for m in ACCESSED_LABEL.finditer(line):
            findings.append(Finding(path, number, "citation", f"Accessed date is not YYYY-MM-DD: {m.group('raw')}"))
        for m in ACCESSED.finditer(line):
            raw = m.group("date")
            try:
                date = dt.date.fromisoformat(raw)
            except ValueError:
                findings.append(Finding(path, number, "citation", f"Accessed date is not a real date: {raw}"))
                continue
            if date > today:
                findings.append(Finding(path, number, "citation", f"Accessed date is in the future: {raw}"))
        if in_refs and not group_accessed and "Accessed:" not in line and not PAPER_CITATION.search(line):
            urls = [u for u in URL.findall(line) if not any(h in u for h in PAPER_HOSTS)]
            if urls:
                findings.append(Finding(path, number, "citation", f"web source without `— Accessed: YYYY-MM-DD`: {urls[0]}"))
    return findings


def check_placeholders(path: str, text: str) -> list[Finding]:
    return [
        Finding(path, number, "placeholder", f"placeholder text: {m.group(1)}")
        for number, line in prose_lines(text)
        if (m := PLACEHOLDER.search(line))
    ]


def check_naming(path: str) -> list[Finding]:
    parts = PurePosixPath(path).parts
    findings = []
    for i, part in enumerate(parts):
        stem = part[:-3] if i == len(parts) - 1 and part.endswith(".md") else part
        if stem == "README":
            continue
        if not NAME.match(stem):
            findings.append(Finding(path, 1, "naming", f"not lowercase-hyphen: {part}"))
    return findings


def nearest_index(path: str) -> str | None:
    """The README.md that should list `path`: its own folder's, or the parent's for a README."""
    folder = PurePosixPath(path).parent
    if PurePosixPath(path).name == "README.md":
        folder = folder.parent
    while str(folder) not in (".", ""):
        candidate = folder / "README.md"
        if (ROOT / candidate).exists():
            return str(candidate)
        folder = folder.parent
    return None


def check_index(path: str) -> list[Finding]:
    if PurePosixPath(path).parent == PurePosixPath("."):
        return []
    index = nearest_index(path)
    if index is None:
        if PurePosixPath(path).parent.parent != PurePosixPath("."):
            return [Finding(path, 1, "index", "no README.md above this file")]
        index = "README.md"
        if not (ROOT / index).exists():
            return []
    index_dir = (ROOT / index).parent
    target = (ROOT / path).resolve()
    index_text = (ROOT / index).read_text(encoding="utf-8")
    # READMEs list entries either as links or as `name.md` / `name/` code spans.
    if PurePosixPath(path).name == "README.md":
        entry = target.parent.relative_to(index_dir.resolve()).as_posix() + "/"
    else:
        entry = target.relative_to(index_dir.resolve()).as_posix()
    if f"`{entry}`" in index_text:
        return []
    for _, line in prose_lines(index_text):
        for m in LINK.finditer(line):
            link = (m.group("target") or "").split("#", 1)[0]
            if link and not re.match(r"^[a-z][a-z0-9+.-]*:", link):
                resolved = (index_dir / link).resolve()
                if resolved == target or (resolved.is_dir() and resolved / "README.md" == target):
                    return []
    return [Finding(path, 1, "index", f"not linked from {index}")]


def lint(path: str, today: dt.date) -> list[Finding]:
    text = (ROOT / path).read_text(encoding="utf-8")
    findings = check_naming(path) + check_index(path) + check_links(path, text) + check_citations(path, text, today)
    if is_document(path):
        findings += check_sections(path, text) + check_placeholders(path, text)
    return findings


def stale(paths: list[str], limit: int, by: str) -> int:
    rows = []
    for path in paths:
        if not is_document(path):
            continue
        dates = sorted(
            d for m in ACCESSED.finditer((ROOT / path).read_text(encoding="utf-8"))
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d := m.group("date"))
        )
        if dates:
            rows.append((dates[-1], dates[0], len(dates), path))
    # `newest` finds documents nobody has checked lately; `oldest` finds old sources
    # that a recent date elsewhere in the same document would hide.
    rows.sort(key=lambda r: (r[1], r[0], r[3]) if by == "oldest" else r)
    print("newest_accessed\toldest_accessed\tsources\tpath")
    for row in rows[:limit]:
        print("\t".join(map(str, row)))
    return 0


def expand(args: list[str]) -> list[str]:
    everything = tracked_markdown()
    selected = []
    for arg in args:
        absolute = Path(arg).resolve()
        if not absolute.is_relative_to(ROOT):
            absolute = (ROOT / arg).resolve()  # a repo-relative path given from elsewhere
        rel = str(absolute.relative_to(ROOT))
        if (ROOT / rel).is_dir():
            selected += [p for p in everything if p.startswith(rel.rstrip("/") + "/")]
        else:
            selected.append(rel)
    return sorted(set(selected))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="*", help="files or directories to lint (default: all)")
    parser.add_argument("--changed", action="store_true", help="lint documents changed since the merge base")
    parser.add_argument("--base", default="main", help="base branch for --changed (default: main)")
    parser.add_argument("--stale", nargs="?", type=int, const=10, metavar="N",
                        help="list the N least recently verified documents (default: 10)")
    parser.add_argument("--by", choices=("newest", "oldest"), default="newest",
                        help="rank --stale by each document's newest or oldest Accessed date (default: newest)")
    parser.add_argument("--list", action="store_true", help="print the selected files and exit")
    args = parser.parse_args()

    if args.changed:
        paths = changed_markdown(args.base)
    elif args.paths:
        paths = expand(args.paths)
    else:
        paths = tracked_markdown()

    if args.list:
        print("\n".join(paths))
        return 0
    if args.stale is not None:
        return stale(paths, args.stale, args.by)

    today = dt.date.today()
    findings = [f for path in paths for f in lint(path, today)]
    for finding in findings:
        print(finding)
    print(f"{len(paths)} files checked, {len(findings)} findings", file=sys.stderr)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
