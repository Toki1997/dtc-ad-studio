# Team: who works in this repo, and whose word is a rule

| Person | Role | Git name | Can write rules directly? |
|---|---|---|---|
| (owner) | Owner, creative lead, publishes ads | | Yes: their words go straight into `RULES.md` |
| (editor) | Video editor | | No: proposes rules, the owner approves |

## Authority
1. Owner feedback = rule. Fix it, write it into `RULES.md` as BAD and GOOD in their words, log it, push.
2. Editor feedback = fix + log + proposed rule (`RULES-PROPOSED.md`).
3. Taste (a preference like "warmer music") goes to `learnings/PATTERNS.md`, not a rule.
4. If two people disagree, log both, flag it to the owner, keep the current rule until they decide.
5. Hook bank and library: everyone adds directly.

## Every session
Start: pull (the SessionStart hook shows new feedback). End: `bash tools/sync.sh` (the SessionEnd hook does it). Never leave work unpushed overnight.
One feedback file per note and one row per hook, so merges do not collide. On a git conflict in a shared file keep both rows.

## Review app
Run `python3 tools/app.py` (http://localhost:8765). Pick your name top right once. The person whose name is on the job (`made_by`) approves it.
Video review copies live in `app_media/<JOB>/` and travel through git, so after a pull everyone sees the same jobs. No relay needed.

## Credits
Each person uses their own Higgsfield account. Suggested caps: 400 credits a job, 800 a day, 150 a generation. Log every batch in `learnings/SPEND.md`.
