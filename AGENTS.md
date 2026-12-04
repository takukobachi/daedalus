# Daedalus — Agent Guidelines

Technical analysis repository (documentation only; no application source code).
See `README.md` for the project overview and philosophy.

This file is the single source of shared rules for every coding agent: Codex
reads it directly, and Claude Code imports it from `CLAUDE.md`. Edit shared rules
here; agent-specific additions belong in that agent's own file (e.g.
`CLAUDE.md`).

These guidelines are kept in English for precision. The documents agents
*produce*, however, follow the Language Policy below.

---

## 1. Repository Structure & Conventions

Top-level layout:

```tree
daedalus/
├── hardware/      # Computer hardware analysis (CPU, accelerators, HW/SW interface, ...)
├── software/      # Software analysis (OS, distributed systems, platforms, ...)
├── engineering/   # Physical engineering systems (aerospace, automotive, robotics, energy, ...)
├── foundations/   # Foundational theory (mathematics, physics, ...) behind the analyses
├── references/    # Reference materials (papers, books, articles)
└── tools/         # Scripts that check documents against the rules below
```

Conventions:

- **Per-directory README**: every top-level directory and every major
  subdirectory contains a `README.md` that states its scope and indexes the
  documents inside it. When adding a new document, update the nearest README's
  index. When creating a new subdirectory, add its `README.md` in the same change.
- **Create subdirectories on demand**: only when the first item needs one — no
  empty placeholder directories.
- **Scope edits**: keep changes to the requested document and its closely related
  index files.

### File Naming

English only, lowercase with hyphens.

- **Directories**: a short topic noun (e.g. `cpu/`, `cloud/`). Do not repeat the
  parent's name (`hardware/security/`, not `hardware/hardware-security/`) or add a
  synonym as a second word.
- **Documents**: a name that identifies the content on its own, even if it overlaps
  the directory name (e.g. `cloud-iam-authorization.md`). Avoid filler such as
  `-analysis` or `-and-`.
- Add a new directory when a topic does not belong to an existing one; merge a
  single-document directory only when it is clearly part of another topic.

---

## 2. Language Policy

- **Major documents**: Japanese.
- **Technical terms**: keep the English original alongside the Japanese on first
  use, e.g. `命令セット (ISA)`.
- **Code comments**: English preferred.

---

## 3. Document Templates

Section headings are `## 日本語 (English)`, e.g. `## 概要 (Overview)` — the
lists below give the English names. Every analysis and foundations document
ends with `## 参考文献 (References)`. In `engineering/` documents, Security
Considerations may be replaced by a domain-appropriate section, e.g.
`## 運用・安全考察 (Operational & Safety Considerations)`.

### Analysis Documents — Required Sections

1. Overview / 概要
2. Methodology / 方法論
3. Findings / 発見事項
4. Architecture / アーキテクチャ
5. Technical Details / 技術詳細
6. Security Considerations / セキュリティ考察
7. Conclusions / 結論

### Foundations Documents — Required Sections

For documents under `foundations/` (mathematics, physics, and other theory):

1. Overview / 概要
2. Prerequisites / 前提知識 — assumed background and prerequisite documents in the series
3. Main Content / 本論 — definitions, theorems, and intuition, built up from the basics
4. Engineering Connections / 工学への接続 — why the theory matters for engineered systems
5. Applications within Daedalus / Daedalus内の応用 — relative links to the analysis documents this theory supports
6. References / 参考文献 — textbooks and papers per the Citations standard

---

## 4. Writing Standards

### Code in Documents

When quoting code from an analyzed system, give the language, a short purpose,
and the source location with line numbers (e.g. `src/net/protocol.c` lines
145-160). Pseudocode is language-agnostic and states its complexity and
assumptions.

### Diagrams

- **Mermaid inline** is the default — it is version-controllable and renders on
  GitHub. Use it for architecture, sequence, and state diagrams.
- Only when Mermaid cannot express a diagram, use PlantUML/draw.io and commit
  both the source and a rendered SVG.
- Use consistent notation (UML, C4). Include a legend for any custom notation.

### Citations

- Papers: `Author, A. (Year). Title. *Journal*, vol(issue), pages. DOI`
- Web: `[Title](URL) — Accessed: YYYY-MM-DD`
- Store source material under `references/papers/`, `references/books/`, or
  `references/articles/` (creating the subdirectory as needed).

### Source Hierarchy & Conflicts

Prefer primary, verifiable sources, and reconcile disagreements honestly rather
than picking a single number.

- **Priority (high → low)**:
  1. **Primary / peer-reviewed** — official datasheets & specifications, standards
     bodies (ISO, SAE, IEEE, RFC, …), peer-reviewed papers, first-party measurements.
  2. **Reputable secondary** — specialist press, expert technical explainers.
  3. **Tertiary** — wikis, forums, blogs. Use only to *discover* sources; cite the
     primary source they point to, not the wiki/blog itself.
- **Official ≠ neutral**: first-party material is authoritative for a vendor's own
  facts but is also marketing. Distinguish *target / spec* figures from
  *demonstrated / as-built* ones, and label which a number is.
- **Independent verification can outrank authority**: a third-party measurement or
  teardown may be stronger evidence than a vendor's claim.
- **On conflict**: take the higher tier. When same-tier sources disagree, or a
  fast-moving figure is in flux, do not assert one value — give the range, the
  access date, and the target-vs-demonstrated distinction.

---

## 5. Research Workflow

- Evidence is required for every claim — link to the source, file/line, or
  datasheet that supports it.
- Verify web or time-sensitive facts at writing time rather than relying on
  memory.
- Match the source to the claim: enduring principles → textbooks / peer-reviewed /
  standards; product-specific figures → first-party official cross-checked with an
  independent source; time-sensitive status → dated reporting framed "as of
  <date>".
- Triangulate load-bearing quantitative claims across at least two independent
  sources, ideally crossing tiers; if they cannot be reconciled, report the
  uncertainty per **Source Hierarchy & Conflicts**.

### Repository Skills

Shared skills live in `.agents/skills/<name>/` (read by Codex) and are
symlinked from `.claude/skills/<name>` (read by Claude Code). They run only
when invoked by name: `/<name>` in Claude Code, `$<name>` in Codex. Edit the copy
under `.agents/skills/`.

- `verify-doc` — fact-check a document against its cited sources; report-only.
- `refresh-docs` — re-check the time-sensitive claims of the least recently
  verified documents; ships at most one PR of proven updates.

---

## 6. Quality Rules

- Analysis depth defaults to Level 3 (complete): all protocols, edge cases,
  failure modes, security, and optimization.
- No placeholder text (TODO, TBD); all required sections complete before delivery.
- Before opening a PR, run `python3 tools/doc_lint.py --changed` and fix every
  finding. It checks the mechanical rules (required sections, heading format,
  README index, relative links, `Accessed:` dates, placeholders, file names);
  see `tools/README.md`.
- No sensitive information (API keys, tokens, passwords) — redact as `█████████`.

---

## 7. Git Conventions

Commit messages: `<type>(<scope>): <subject>`.
Types: `docs`, `analysis`, `spec`, `tools`, `refactor`, `fix`, `chore`.
Use `docs(<area>)` for adding or updating documents, where `<area>` is the
subdirectory name (e.g. `docs(compilers-runtimes)`, `docs(foundations)`);
use `chore(<agent>)` for agent configuration (e.g. `chore(claude)`).

Changes are merged via pull requests. Since this is a documentation/analysis
repository (not implementation), PRs do not require a test plan.

---

## 8. Security & Ethics

**Permitted**: public system analysis, interoperability reverse engineering,
defensive security research, educational documentation, protocol documentation.

**Prohibited**: copy-protection circumvention for piracy, malicious tools,
proprietary code sharing, undisclosed exploits, unauthorized analysis.
