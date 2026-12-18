---
name: "dtc-hook-bank"
description: "Use before writing any hook, headline or opening line, and whenever a hook is added or a result comes in. Every hook, its parent and its results live in hooks/hook_bank.json."
---
# Hook bank

`hooks/hook_bank.json` is the memory of every hook. Read it for the line before writing new hooks: copy what won, avoid what lost.

## Write hooks
1. Read `lines/<id>.json`, the bible, `learnings/PATTERNS.md`, the top hooks of the line (`python3 tools/hook_bank.py list --line <id> --top 10`).
2. Each new hook has a parent (the hook it iterates on, or a competitor hook it ports) and one change (angle, scene, words).
3. Headline: 2 lines, at most 40 characters, no em dash, no hyphens. Spoken line: one short sentence, 2 to 3 s.
4. Angles to rotate: audience call-out, pattern interrupt, pride ("I made this"), calm, display at home, price shock, gift, social scene.
5. Lint: `python3 tools/script_lint.py <line> <file>`.
6. Add them: `python3 tools/hook_bank.py add --line <id> --on-screen "TEXT|LINE 2" --spoken "..." --parent <id|none> --ad "<ad name>"`.

## Results
After launch: `python3 tools/hook_bank.py result <hook id> --window "Nov 1-Dec 6" --purchases 120 --cpa 18.4 --ctr 1.9 --hook-rate 31`.
Then decide kill, fix or iterate and write the evidence into `learnings/PATTERNS.md`.

## Competitor hooks
`--source competitor:<brand>` with the ad link in `--ad`. Port the formula, never the words or art.
