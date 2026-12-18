---
name: "dtc-feedback-loop"
description: "Use the moment anyone says something is wrong, a hook is picked over others, or a Fix/Reject note arrives from the review app. Turns feedback into a fix, a log, a rule and a skill change."
---
# Feedback loop (RUNBOOK has the full order)

1. Fix the thing now. Rewrite only what the note says, in their words.
2. Log it: `python3 tools/feedback_new.py --who <name> --job <JOB> --line <id> --made-by <maker> --said "<their words>" --bad "<what was wrong>" --good "<what good looks like>" [--scope "this video|this line|all lines"] [--rule]`
   - `--rule` only when the OWNER said it: it appends BAD and GOOD to `RULES.md`.
   - An editor's note: the tool writes a row in `RULES-PROPOSED.md` instead.
   - A taste call ("I prefer warmer music"): add `--type preference`, it goes to `learnings/PATTERNS.md`.
3. Wire it into the skill that should have caught it (edit that SKILL.md). A word goes into `tools/script_lint.py`.
4. Add the lesson to the concept row in `learnings/CONCEPTS.md`.
5. `bash tools/sync.sh "<what>"`.
Review-app notes arrive as files in `feedback/<line>/` with `status: proposed`: read them, do steps 1 and 3 to 5.
Monday: list every `status: proposed` entry and every open `RULES-PROPOSED.md` row for the owner in one message.
