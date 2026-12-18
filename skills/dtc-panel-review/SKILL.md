---
name: "dtc-panel-review"
description: "Use before the owner or maker sees any script, hook set or finished video: lint, a 4-agent panel (comments only) and a separate reviewer."
---
# Lint, panel, reviewer

1. Lint: `python3 tools/script_lint.py <line> <file>`. Fix every fail.
2. Panel, 4 subagents with fresh context, each only comments (no rewriting): Winner (does it keep what won before?), Line (fits the line and brand voice?),
   Product truth (every claim on the page?), Avatar (would the buyer stop and believe it?). Ask the Agent tool for the four only when the person asked for a panel
   or the stakes need it; otherwise run the four checks yourself and say so.
3. Reviewer: one separate subagent grades against RULES.md + `dtc-claims-check` + the reference + the live product page. Output a pass/fail list, no rewrite.
   The maker never grades their own work.
4. A panel question that caused a real change goes into `learnings/PANEL_QUESTIONS.md`.
5. Only then show the person, and list what the panel and reviewer flagged.
