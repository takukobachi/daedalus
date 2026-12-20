#!/usr/bin/env python3
"""Tests for doc_lint.py: each rule must fire on a known mistake and stay quiet on a clean document.

Run: python3 tools/test_doc_lint.py
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

LINT = Path(__file__).resolve().parent / "doc_lint.py"

ANALYSIS_SECTIONS = """\
## 概要 (Overview)

本文。

## 方法論 (Methodology)

## 発見事項 (Findings)

## アーキテクチャ (Architecture)

## 技術詳細 (Technical Details)

## {security}

## 結論 (Conclusions)

## 参考文献 (References)

[^a]: Example. *Spec*. [example.com](https://example.com/spec) — Accessed: 2026-11-28.
[^b]: Author, A. (2021). Title. *Proc. Conf*. — [usenix.org](https://www.usenix.org/x)

**一次資料** — Accessed: 2026-11-07

- [Grouped source](https://docs.example.org/a) — 見出し行の日付でまとめて記録する。
"""


def analysis(security: str = "セキュリティ考察 (Security Considerations)", extra: str = "") -> str:
    return "# Title\n\n" + ANALYSIS_SECTIONS.format(security=security) + extra


class DocLintTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=self.root, check=True)
        self.write("software/README.md", "- `apis/` — APIs\n")
        self.write("software/apis/README.md", "- `good-doc.md` — clean\n")
        self.write("software/apis/good-doc.md", analysis())

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write(self, path: str, text: str) -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(textwrap.dedent(text), encoding="utf-8")

    def lint(self, *args: str) -> tuple[int, str]:
        env = {**os.environ, "DOC_LINT_ROOT": str(self.root)}
        run = subprocess.run([sys.executable, str(LINT), *args], env=env, capture_output=True, text=True)
        return run.returncode, run.stdout

    def assert_finding(self, rule: str, fragment: str) -> None:
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assertTrue(
            any(f"[{rule}]" in line and fragment in line for line in out.splitlines()),
            f"expected [{rule}] containing {fragment!r}, got:\n{out}",
        )

    def test_clean_tree_passes(self) -> None:
        code, out = self.lint()
        self.assertEqual((code, out), (0, ""))

    def test_missing_section(self) -> None:
        self.write("software/apis/good-doc.md", analysis().replace("## 方法論 (Methodology)\n", ""))
        self.assert_finding("sections", "Methodology")

    def test_heading_without_english(self) -> None:
        self.write("software/apis/good-doc.md", analysis().replace("## 結論 (Conclusions)", "## 結論"))
        self.assert_finding("sections", "日本語 (English)")

    def test_references_not_last(self) -> None:
        self.write("software/apis/good-doc.md", analysis(extra="\n## 付録 (Appendix)\n"))
        self.assert_finding("sections", "参考文献")

    def test_engineering_may_replace_security(self) -> None:
        self.write("engineering/README.md", "- `energy/` — energy\n")
        self.write("engineering/energy/README.md", "- `grid.md` — grid\n")
        self.write("engineering/energy/grid.md", analysis("運用・安全考察 (Operational & Safety Considerations)"))
        self.assertEqual(self.lint()[0], 0)
        self.write("software/apis/good-doc.md", analysis("運用・安全考察 (Operational & Safety Considerations)"))
        self.assert_finding("sections", "Security Considerations")

    def test_foundations_template(self) -> None:
        self.write("foundations/README.md", "- `math/` — math\n")
        self.write("foundations/math/README.md", "- `svd.md` — svd\n")
        self.write("foundations/math/svd.md", analysis())
        self.assert_finding("sections", "Prerequisites")

    def test_unindexed_document(self) -> None:
        self.write("software/apis/orphan.md", analysis())
        self.assert_finding("index", "orphan.md")

    def test_unindexed_subdirectory(self) -> None:
        self.write("software/cloud/README.md", "")
        self.assert_finding("index", "software/cloud/README.md")

    def test_broken_relative_link(self) -> None:
        self.write("software/apis/good-doc.md", analysis(extra="\n[x](../missing.md)\n"))
        self.assert_finding("links", "../missing.md")

    def test_link_inside_code_is_ignored(self) -> None:
        self.write("software/apis/good-doc.md", analysis(extra="\n```\n[x](../missing.md)\n```\n"))
        self.assertEqual(self.lint()[0], 0)

    def test_web_source_without_accessed(self) -> None:
        undated = "[^c]: Vendor page. [v.com](https://v.com/p)\n\n**一次資料**"
        self.write("software/apis/good-doc.md", analysis().replace("**一次資料**", undated))
        self.assert_finding("citation", "https://v.com/p")

    def test_malformed_and_future_dates(self) -> None:
        self.write("software/apis/good-doc.md", analysis(extra="[^c]: X. https://x.org — Accessed: 2026/11/28.\n"))
        self.assert_finding("citation", "not YYYY-MM-DD")
        self.write("software/apis/good-doc.md", analysis(extra="[^c]: X. https://x.org — Accessed: 2999-01-01.\n"))
        self.assert_finding("citation", "future")

    def test_placeholder(self) -> None:
        self.write("software/apis/good-doc.md", analysis(extra="\nTBD: 後で書く\n"))
        self.assert_finding("placeholder", "TBD")

    def test_quoted_placeholder_is_ignored(self) -> None:
        self.write("software/apis/good-doc.md", analysis(extra="\n承認日の欄は「TBD」のままである。\n"))
        self.assertEqual(self.lint()[0], 0)

    def test_naming(self) -> None:
        self.write("software/apis/Bad_Name.md", analysis())
        self.write("software/apis/README.md", "- `good-doc.md`\n- `Bad_Name.md`\n")
        self.assert_finding("naming", "Bad_Name.md")

    def test_changed_only_lints_the_diff(self) -> None:
        subprocess.run(["git", "add", "-A"], cwd=self.root, check=True)
        subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "base"],
            cwd=self.root, check=True,
        )
        self.write("software/apis/new-doc.md", analysis().replace("## 結論 (Conclusions)\n", ""))
        code, out = self.lint("--changed")
        self.assertEqual(code, 1)
        self.assertTrue(all(line.startswith("software/apis/new-doc.md") for line in out.splitlines()), out)

    def test_list_prints_selection(self) -> None:
        code, out = self.lint("--list", "software/apis")
        self.assertEqual((code, out.split()), (0, ["software/apis/README.md", "software/apis/good-doc.md"]))

    def test_stale_orders_by_newest_accessed(self) -> None:
        self.write("software/apis/old-doc.md", analysis().replace("2026-11-28", "2025-01-01").replace("2026-11-07", "2025-02-01"))
        self.write("software/apis/README.md", "- `good-doc.md`\n- `old-doc.md`\n")
        code, out = self.lint("--stale", "1")
        self.assertEqual(code, 0)
        self.assertIn("2025-02-01\t2025-01-01\t2\tsoftware/apis/old-doc.md", out)

    def test_stale_by_oldest_finds_a_hidden_old_source(self) -> None:
        self.write("software/apis/mixed-doc.md", analysis().replace("2026-11-07", "2025-01-01"))
        self.write("software/apis/good-doc.md", analysis().replace("2026-11-28", "2026-11-08"))
        self.write("software/apis/README.md", "- `good-doc.md`\n- `mixed-doc.md`\n")
        self.assertIn("software/apis/good-doc.md", self.lint("--stale", "1")[1])
        self.assertIn("software/apis/mixed-doc.md", self.lint("--stale", "1", "--by", "oldest")[1])


if __name__ == "__main__":
    unittest.main(verbosity=1)
