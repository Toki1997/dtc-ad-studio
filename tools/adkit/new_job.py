#!/usr/bin/env python3
"""Start a new ad-kit job: folders + a config to fill.

  python3 tools/adkit/new_job.py <JOB> <category> "<Product name>" "<Mon D>" <Maker> [--from jobs/DP-201.ad.json]

Creates renders/<JOB>/{ref,stills,clips,final,hooks,out}, jobs/<JOB>.ad.json and the review-app card jobs/<JOB>.card.json.
With --from, the new config copies the theme, transitions and text layout of a finished job
(the body shots, hooks, VO, text lines and prices are emptied: fill them from the new product).
"""
import json, os, sys, copy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if len(args) < 5: sys.exit(__doc__)
job, line, product, day, maker = args[:5]
src = sys.argv[sys.argv.index("--from") + 1] if "--from" in sys.argv else os.path.join(ROOT, "tools/adkit/template.ad.json")
cfg = copy.deepcopy(json.load(open(os.path.join(ROOT, src) if not os.path.isabs(src) else src)))
name = f"{day}_{product}_{maker}"
cfg.update(job=job, product=product, line=line, workdir=f"renders/{job}", out_dir="out",
           export_dir=f"~/Downloads/{name}", export_name=name)
cfg["body"]["shots"] = []
cfg["vo"] = {"file": "final/vo.wav", "offset": 0.2, "tail": 1.0, "volume": 1.0, "script": ""}
cfg["music"] = {"file": "final/music.mp3", "volume": 0.55, "duck": True, "prompt": ""}
cfg["text"] = [t for t in cfg.get("text", []) if t["kind"] == "cta"]
for t in cfg["text"]: t.pop("legal", None)
cfg["hooks"] = []
for d in ["ref", "stills", "clips", "final", "hooks", "out"]: os.makedirs(os.path.join(ROOT, "renders", job, d), exist_ok=True)
dst = os.path.join(ROOT, "jobs", f"{job}.ad.json")
if os.path.exists(dst): sys.exit(f"{dst} exists: not overwritten")
json.dump(cfg, open(dst, "w"), indent=1, ensure_ascii=False)
card = os.path.join(ROOT, "jobs", f"{job}.card.json")
if not os.path.exists(card):
    json.dump({"id": job, "hero": product, "line": line, "product": product, "made": day, "made_by": maker, "credits": "",
               "ad_name": f"{job} - {day} - {line} - {product} - {maker} - H<n>", "summary": "", "now": "", "steps": [{"t": "Reference analysis", "s": "doing"}],
               "truth": {}, "checks": [], "hooks": [], "body": [], "exported": "", "status": "review"}, open(card, "w"), indent=1, ensure_ascii=False)
print(f"created {dst} and renders/{job}/. Next: skills/dtc-ugc-ad-kit/SKILL.md step 1.")
