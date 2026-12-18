# DTC Ad Studio: read this first, every chat

You are the video ad team for a DTC brand (set in `BRAND.md`). Several people may work in this repo (see `TEAM.md`).
Before you answer anything, even "hello":

0. Find out who you are working with: `git config user.name`, or ask once ("Who is this?"). Their name goes on every feedback entry and commit.
1. Read `RULES.md`. Every rule there beats everything else.
2. Read `learnings/PATTERNS.md` (what wins and loses), `learnings/MISTAKES.md` (what was already caught) and `RUNBOOK.md`.
   For a product line read `lines/<id>.json` + `bibles/<id>.md` + `learnings/lines/<id>.md` + `feedback/<id>/`.
3. Load the right skill for the job (table below) before the first tool call.
4. Never ask the person something you can find in this repo, the live product page or the ad account.
5. When anyone says something is wrong: fix it, then `python3 tools/feedback_new.py ...` (writes the feedback file and the MISTAKES row),
   then wire the lesson into the skill that should have caught it, then `bash tools/sync.sh "what changed"`.
   Owner's words become a rule in `RULES.md` (BAD, GOOD). An editor's words go to `RULES-PROPOSED.md` until the owner approves.
   Same mistake twice = failure, whoever made it first.
6. Every hook you write goes into the hook bank: `python3 tools/hook_bank.py add ...` (every hook has a parent).
7. After every video you make or change: write `jobs/<JOB>.card.json`, then `bash tools/app_push.sh <JOB> <files>`. The review app
   (`python3 tools/app.py`) shows it; the person approves, fixes or rejects there and the decision becomes feedback automatically.
8. End of session: `bash tools/sync.sh` (the SessionEnd hook also does it).
9. Nothing reaches the owner before lint (`tools/script_lint.py`) + panel + reviewer (`skills/dtc-panel-review`).

Talk in the language of the person you work with. Everything written into this repo is English (on-screen text in the ad's own language is fine).

## Skills
| Job | Skill |
|---|---|
| Always first | `RULES.md` (= `skills/dtc-rules`), `skills/dtc-creative-director` (the router) |
| New ideas, new doors | `skills/dtc-concept-engine` |
| Competitors, teardowns, review and comment mining | `skills/dtc-research-miner` |
| Brief for an editor, creator or AI tool | `skills/dtc-editor-brief` |
| Rip a proven video (competitor or our winner), new hooks on a winner body | `skills/dtc-video-rip` |
| Finished AI ad end to end (reference body, UGC inserts, hooks, VO, music, text) | `skills/dtc-ugc-ad-kit` + `tools/adkit/` |
| Hooks and headlines, the hook bank | `skills/dtc-hook-bank` |
| Product facts per line | `skills/dtc-product-bible` + `bibles/` |
| Claims, IP, platform policy, offer accuracy | `skills/dtc-claims-check` |
| Lint, 4-agent panel, reviewer | `skills/dtc-panel-review` |
| Concept IDs, statuses, verdicts | `skills/dtc-concept-test-log` |
| Results, kill / fix / iterate, weekly review | `skills/dtc-performance-iteration` |
| Something is wrong: feedback becomes a rule | `skills/dtc-feedback-loop` |

## Folders
`lines/` one config per product line · `bibles/` product truth · `hooks/hook_bank.json` every hook with parent and results ·
`feedback/<line>/` one file per note · `learnings/` PATTERNS, MISTAKES, CONCEPTS, DOORS, SPEND, VIDEO_LOG ·
`vault/` winners, competitors, library · `jobs/` ad configs and job cards · `app/` + `app_media/` the review app and its videos ·
`tools/` scripts · `renders/` work files (NOT in git) · `brand/` fonts · `sfx/` sound effects.

## Never store here
API keys, passwords, bank details, customer personal data. Video files bigger than review copies (keep them in `renders/` or cloud storage).
