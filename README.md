# DTC Ad Studio

A repo that turns Claude Code into a video ad team for any DTC brand: it remakes proven reference videos with your product,
builds hooks, keeps a hook bank, records every piece of feedback as a rule, and shows the work in a local review app.

Start with `SETUP.md` (15 minutes), then `BRAND.md` and your first product line (`lines/_TEMPLATE.json`).

| You want to | Do |
|---|---|
| Make an ad | Ask Claude: "make an ad for <product>, reference <video>". It follows `skills/dtc-ugc-ad-kit` |
| Review and approve | `python3 tools/app.py` then open http://localhost:8765 |
| Add a hook or a competitor ad | the app's Hook bank tab, or `python3 tools/hook_bank.py add ...` |
| Give feedback | in the app (Fix / Reject with a note) or in chat. Claude files it and updates the rules |
| Share with a teammate | `git push`, they clone it, `bash tools/sync.sh` keeps everyone in step |

## What is inside
`CLAUDE.md` (what Claude reads first) · `RULES.md`, `RULES-PROPOSED.md`, `TEAM.md`, `RUNBOOK.md`, `BRAND.md` · `skills/` (14 skills) ·
`tools/` (`app.py` review app, `hook_bank.py`, `feedback_new.py`, `script_lint.py`, `sync.sh`, `app_push.sh`, `doctor.sh`, `adkit/` the ad builder) ·
`lines/`, `bibles/`, `hooks/`, `feedback/`, `learnings/`, `vault/` (your data, empty at the start) · `jobs/examples/` two real ad configs.
