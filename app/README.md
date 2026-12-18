# Review app

`python3 tools/app.py` then open http://localhost:8765. Tabs: Studio (jobs, videos, Approve / Fix / Reject), Hook bank (add hooks, add results),
Feedback (file a note), Rules. Set `owner` and `people` in `app/config.json`.

Everything the app saves is a file in the repo (`jobs/<JOB>.decisions.json`, `feedback/`, `hooks/hook_bank.json`, `RULES*.md`).
Run `bash tools/sync.sh` after a review session so the team sees it. Videos: `bash tools/app_push.sh <JOB> <files>` (540p copies in `app_media/<JOB>/`).

## Job card: `jobs/<JOB>.card.json`
```json
{
  "id": "BB-001", "hero": "Banana Bowl", "line": "my-line", "product": "Product name", "made": "Dec 18", "made_by": "Toki",
  "credits": "about 79", "ad_name": "BB-001 - Dec 18 - Line - Banana Bowl - Toki - H<n>",
  "summary": "One or two sentences: what this video is.",
  "now": "Where the job is and what the maker should do next.",
  "steps": [{"t": "Stills", "s": "done"}, {"t": "Hook 1", "s": "doing"}],
  "truth": {"Price on Dec 18": "$26.99", "Size": "unknown"},
  "checks": [{"text": "Panel and reviewer not run yet.", "warn": true}],
  "hooks": [{"n": 1, "on_screen": "LINE ONE|LINE TWO", "parent_ad": "winner it comes from", "angle": "short angle", "change": "what is new",
             "stage": "Finished ad", "final": "media/BB-001/Hook1_9x16.mp4"}],
  "body": [{"n": 1, "t": "0:00-0:03", "kind": "B-roll", "what": "what happens", "video": "media/BB-001/body_A.mp4"}],
  "exported": "~/Downloads/Dec 18_Banana Bowl_Toki/", "status": "review"
}
```
Media paths are always `media/<JOB>/<file name>`. `video` = raw clip, `final` = finished ad. Either may be left out.
