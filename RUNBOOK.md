# RUNBOOK: how a video job runs, and how feedback becomes learning

One repo, one brain for all product lines. A new product line is a config file + a bible, not a new system.

## Every job starts the same
0. Product line: read `lines/<id>.json`, `bibles/<id>.md`, `learnings/lines/<id>.md`, `feedback/<id>/`, `vault/library/<id>/`.
1. Read `RULES.md`, `learnings/PATTERNS.md`, `learnings/MISTAKES.md`.
2. Lessons sweep: if you resume an older job, check it against every rule and MISTAKES row added since.
3. Load the skill for the job (CLAUDE.md table).

## The pipeline (one concept)
1. Reference: a proven ad (competitor running 60+ days, or your own winner in `vault/winners/`). Teardown in `breakdowns/`.
2. Hooks: write them theirs vs ours, every hook gets a parent in `hooks/hook_bank.json` (`tools/hook_bank.py add`).
3. Lint: `python3 tools/script_lint.py <line> <file>` (fails = rewrite before anyone sees it).
4. Panel (4 agents, comment only) and reviewer (separate agent): `skills/dtc-panel-review`.
5. The maker approves each stage in the review app: stills, body parts, hook 1, more hooks (RULES #10).
6. Build the ad with `tools/adkit` (`skills/dtc-ugc-ad-kit`).
7. Deliver: `~/Downloads/<Mon D>_<Product>_<Maker>/..._Hook N.mp4`. The owner publishes.
8. Log: concept row in `learnings/CONCEPTS.md`, hooks in the hook bank, spend in `learnings/SPEND.md`, job in `learnings/VIDEO_LOG.md`. `bash tools/sync.sh`.

## How feedback is given (all four count)
- In chat: the person's own words. Strongest signal.
- In the review app: Approve, Fix with a note, Reject. A note becomes a feedback file automatically.
- Picks: when they choose one hook or music over others, log it in `learnings/PATTERNS.md` (picked vs passed over).
- Reject: just reject, no rewrite, no question back.

## What happens to a note (in this order)
1. Fix the thing.
2. Log it: `python3 tools/feedback_new.py --who <name> --job <JOB> --line <id> --said "<their words>" --bad "..." --good "..." [--rule]`.
   It writes `feedback/<line>/<date>_<who>_<job>_<slug>.md`, a row in `learnings/MISTAKES.md`, and a row in `learnings/lines/<line>.md`.
3. Owner's note: it is a rule (`--rule` appends BAD and GOOD to `RULES.md`). Editor's note: `RULES-PROPOSED.md` until approved.
4. Write it into the skill that should have caught it. A banned word also goes into `tools/script_lint.py`.
5. Add the lesson to the concept row in `learnings/CONCEPTS.md`.
6. `bash tools/sync.sh "<what>"`.
Same mistake twice = failure.

## Learning from results
When ads run, put results on the hook rows (`python3 tools/hook_bank.py result <id> --purchases N --cpa X --ctr Y --window "..."`).
Then kill, fix or iterate (`learnings/PATTERNS.md` says what wins). Winners get a file in `vault/winners/` with transcript and why it won.

## Add a product line
1. `lines/<id>.json` from `lines/_TEMPLATE.json`. 2. `bibles/<id>.md` from `bibles/_TEMPLATE.md` (word for word from the live page).
3. `assets/<id>/<hero>/` product photos. 4. Seed: winners to `vault/winners/`, competitor ads to `vault/competitors/`, hooks to the hook bank.
5. Banned words into the line config. 6. First concept.
