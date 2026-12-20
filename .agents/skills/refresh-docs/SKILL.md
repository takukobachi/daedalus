---
name: refresh-docs
description: "Freshness audit for Daedalus documents: pick the least recently verified documents, re-check their time-sensitive claims against current sources, and ship at most one PR of proven updates. Outcome is clean, changed, or blocked. Use for /refresh-docs or $refresh-docs, 'refresh stale docs', '鮮度確認', or a periodic pass over a directory."
disable-model-invocation: true
---

# Refresh documents

A document's time-sensitive claims (versions, status, prices, "as of" figures) go stale while its text stays unchanged. This pass finds what has moved since the sources were last read, proves it, and updates only that.

## Outcomes

Pick one and say which:

- **clean**: every target was re-checked and no file changed, not even an `Accessed:` date. No branch, no PR.
- **changed**: one PR with proven updates. A pass that only moves `Accessed:` dates is **changed** too: without the PR the dates are lost, and the next run picks the same documents again.
- **blocked**: the pass could not finish, or a proven update could not be written safely. Say exactly what blocked it.

## Edit scope

Edit only the target documents, the README that indexes each, and `references/` entries they own. Do not restructure or restyle a document: change only the sentences and references the evidence touches.

## Pass

1. **Pick targets.** Use the paths or directory the user names. Otherwise take the top 3 from `python3 tools/doc_lint.py --stale 3`, restricted to the user's area when one is given. When the user asks for old sources inside otherwise fresh documents, add `--by oldest`. Announce the targets before checking.
2. **List time-sensitive claims.** For each target, list the `time-sensitive` and `product-specific` claims (AGENTS.md §5): versions and release status, dates of pending events, prices and market figures, "as of" statements, claims marked as unverified, and forward references ("今後の〜で扱う") to documents that may now exist in the repository. Skip enduring material. If a target has no such claims, re-read its cited web sources against the claims they support instead, so that the document still gets a current `Accessed:` date.
3. **Re-check.** Run steps 3 and 4 of `.agents/skills/verify-doc/SKILL.md` on that list, with one change: also search for what changed after the claim's `Accessed:` date (new versions, final rules, withdrawals, corrected figures), and cite the newer source.
4. **Decide per claim.**
   - Still true: leave the text. Update that source's `Accessed:` date only if you fetched it in this run.
   - Overtaken: rewrite the claim from the new source, keep the target-vs-demonstrated label, and frame it "as of <today>". Add the new source to the references with today's `Accessed:` date.
   - Contradicted or unclear without a newer source: do not edit. Report it as a finding.
5. **Never bump a date you did not re-read.** An `Accessed:` date records a fetch, not a review.
6. **Ship or stop.** For **changed**: create a branch `docs/refresh-<area>-<YYYYMMDD>` from `main`, run `python3 tools/doc_lint.py --changed` until it is clean, polish the changed Japanese prose with yomiyasu when available (Claude Code), commit as `docs(<area>): ...`, and open one PR. Its body lists each update with the old claim, the new claim, and the source, and the sources whose date alone moved. For **clean** or **blocked**: no PR.

## Report

Reply in Japanese with the outcome, the targets, a table of checked claims (unchanged / updated / finding) with sources, and anything left for the user to decide.

## Harness notes

- Codex: `.codex/config.toml` disables the network for this repository, so each fetch needs approval or the web search tool. A claim you cannot re-check stays unchanged and is listed as not checked; never update it from memory.
