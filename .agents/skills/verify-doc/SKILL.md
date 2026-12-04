---
name: verify-doc
description: "Fact-check a Daedalus document claim by claim against the sources it cites, keeping only findings backed by a quote fetched in this run. Report-only: never edits the document. Use for /verify-doc or $verify-doc, 'verify this doc', 'fact-check this', or before opening a PR that adds or changes an analysis or foundations document."
disable-model-invocation: true
---

# Verify a document

Tell the user which claims in a document its sources do not support. A finding survives only with a quote from a source fetched in this run. Never write a verdict from memory, and never edit the document: the user decides what to fix.

## 1. Scope

- Targets are the paths the user names. With none, use `python3 tools/doc_lint.py --changed --list` and skip `README.md` files.
- Run `python3 tools/doc_lint.py <targets>` and carry its findings into the report unchanged.

## 2. Extract claims

Read each target in full and list its load-bearing claims: numbers with units, dates and versions, spec values, "first / only / largest" claims, attributions ("X announced Y"), and causal claims a conclusion rests on. Skip connective prose and textbook material the document does not attribute to a source.

For each claim record an id (`<section>-<n>`), the line, a short excerpt, the source it cites (footnote or reference entry), and its class from AGENTS.md §5: `enduring`, `product-specific`, or `time-sensitive`.

## 3. Check each claim

Split the claims by H2 section, and split a section with more than about 15 claims by H3. Claims that the Findings section only summarizes go with the section that details them. Give each group to one read-only subagent and launch them together; without subagents, work through the sections in order. Each brief contains the document path, that group's claims, this section of the skill, and "do not edit files". In Claude Code use `subagent_type: "general-purpose"` so the agent can fetch pages.

For each claim, fetch the cited source and return one verdict. Read PDFs as text: a page fetcher often returns raw PDF bytes, so extract the saved file locally (for example with `pdftotext -layout`) and search the text. When the cited URL fails, look for the same primary text elsewhere (the official consolidated text, a standards body's own mirror) before giving up.

| Verdict | Meaning | Evidence required |
|---|---|---|
| `SUPPORTED` | The source states the claim | Verbatim quote (40 words or fewer, original language), URL, and where in the source |
| `CONTRADICTED` | The source states something different | The quote, and the value or wording the claim should have |
| `UNSUPPORTED` | The source was read and does not back the claim | One line on what the source does say |
| `UNREACHABLE` | The cited URL could not be fetched | The error or HTTP status, plus the quote and URL of any primary text that confirms the claim instead |
| `OFFLINE` | A print source (book, paywalled paper) that cannot be read here | None |

Add any flags that apply, whatever the verdict:

- `tier`: the claim rests on a tertiary source (wiki, forum, blog). See AGENTS.md §4, Source Hierarchy & Conflicts.
- `label`: a vendor figure that does not say whether it is a target or spec value or a demonstrated one.
- `single-source`: a load-bearing number backed by only one source. AGENTS.md §5 asks for two independent ones.
- `stale`: a time-sensitive claim with no "as of" date, or one that a newer source has overtaken. Quote the newer source.
- `math`: figures in the document that disagree with each other (sums, ratios, unit conversions). Show the arithmetic.
- `citation`: the reference entry does not match the source: wrong version or date, a link that now shows other content, or a fact the footnote attributes to a source that does not contain it.

## 4. Re-check before reporting

For every `CONTRADICTED`, `UNSUPPORTED`, `stale`, and `math` result, fetch the source again yourself, or redo the arithmetic, and confirm the quote or number. Drop any result you cannot reproduce and count it under "dropped" with the reason. Merge results that share one root cause, such as the same wrong figure repeated in two sections.

## 5. Report

Reply in Japanese with:

1. **対象**: the files, and the `doc_lint.py` result.
2. **カバー率**: claims extracted, then the count for each verdict. `UNREACHABLE` and `OFFLINE` are not passes. List them so the user can check them by hand.
3. **指摘**: a table with id, line, claim excerpt, verdict and flags, evidence (quote and URL), and a one-line suggested fix. Order it by how much the claim matters to the document's conclusions. "検証できた指摘なし" is a valid result.
4. **落とした指摘**: the count, and why each was dropped.

## Harness notes

- Codex: `.codex/config.toml` disables the network for this repository, so each fetch needs approval or the web search tool. A source you cannot fetch is `UNREACHABLE`. Never fill it in from memory.
- Fixing the findings is a separate request. When asked, follow AGENTS.md and run `python3 tools/doc_lint.py --changed` afterwards.
