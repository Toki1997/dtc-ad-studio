---
name: "dtc-editor-brief"
description: "Use to build a video ad from hypothesis to hooks to story to the final brief for an editor, a creator or an AI tool, in screenplay format."
---
# Editor brief (`briefs/<ID>.md`)

Order matters; the maker approves between steps.
1. **Hypothesis:** "This ad works because ___, for ___" + door + reference winner (from the concept engine).
2. **Hooks:** 5 to 10 with parents (`dtc-hook-bank`), headline and spoken line each, lint them.
3. **Story:** 4 to 5 beats: hook · desire/problem · how it works (process) · payoff (finished, in use) · offer + CTA. One sentence each.
4. **Screenplay brief,** a table, one row per shot:
   | # | Time | Part | Shot (what the camera sees) | Action | On-screen text | VO / sound |
   Include: product truth lines (what must be visible, what must not), real size if known, exact offer and date, legal line if licensed.
5. **Production notes:** UGC look (phone, window light), speed rules, music mood, text style, aspect 9:16, safe zones (bottom 150 px clear), deliverables and file names.
6. **For AI production:** the matching prompts from `tools/adkit/prompts.md` per shot, and the reference frames to use for composition only.
7. **Checks before sending:** `tools/script_lint.py`, `dtc-claims-check`, panel + reviewer.
The brief must be enough for someone who has never seen the product page. No "make it pop": say what happens.
