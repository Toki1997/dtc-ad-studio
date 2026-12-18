#!/usr/bin/env python3
"""File one piece of feedback and wire it in (RUNBOOK 'What happens to a note').

  python3 tools/feedback_new.py --who <name> --job <JOB> --line <id|all> --said "<their words>" --bad "<what was wrong>" --good "<what good looks like>"
        [--made-by <maker>] [--product "<name>"] [--scope "this video|this line|all lines"]
        [--type rule|preference|fix-only] [--rule] [--fix "<what you changed>"]
--rule  : the OWNER said it. Appends BAD and GOOD to RULES.md.   (without --rule a rule-type note goes to RULES-PROPOSED.md)
Writes feedback/<line>/<date>_<who>_<job>_<slug>.md, a row in learnings/MISTAKES.md and learnings/lines/<line>.md,
a PATTERNS row for preferences. Then do the skill + CONCEPTS steps by hand and run bash tools/sync.sh.
"""
import argparse, datetime, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent
def cell(s): return re.sub(r"\s+", " ", (s or "").replace("|", "/")).strip()
def append_row(path, row, header=None):
    p = R / path; p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists(): p.write_text((header or "") )
    t = p.read_text()
    if t and not t.endswith("\n"): t += "\n"
    p.write_text(t + row + "\n")
def next_no(path):
    p = R / path
    nums = [int(m.group(1)) for m in re.finditer(r"^\|\s*(\d+)\s*\|", p.read_text(), re.M)] if p.exists() else []
    return (max(nums) + 1) if nums else 1
ap = argparse.ArgumentParser()
for k in ("who", "job", "line", "said", "bad", "good"): ap.add_argument("--" + k, required=True)
ap.add_argument("--made-by", default=""); ap.add_argument("--product", default=""); ap.add_argument("--scope", default="this video")
ap.add_argument("--type", default="rule", choices=["rule", "preference", "fix-only"]); ap.add_argument("--rule", action="store_true"); ap.add_argument("--fix", default="")
a = ap.parse_args()
today = datetime.date.today().isoformat()
status = "rule" if (a.rule and a.type == "rule") else {"preference": "preference", "fix-only": "fix-only"}.get(a.type, "proposed")
slug = re.sub(r"[^a-z0-9]+", "-", a.bad.lower())[:40].strip("-") or "note"
f = R / "feedback" / a.line / f"{today}_{a.who.lower()}_{a.job}_{slug}.md"; f.parent.mkdir(parents=True, exist_ok=True)
f.write_text(f"""---
date: {today}
who: {a.who}
job: {a.job}
product: {a.product}
made_by: {a.made_by or a.who}
line: {a.line}
scope: {a.scope}
type: {a.type}
status: {status}
---

## What they said (their words)
> {a.said}

## What was wrong (BAD)
{a.bad}

## What good looks like (GOOD)
{a.good}

## Fix done
{a.fix or '- (fill in: file / timestamp / what changed)'}

## Where it was written down
- [{'x' if status == 'rule' else ' '}] RULES.md
- [{'x' if status == 'proposed' else ' '}] RULES-PROPOSED.md
- [ ] skill: skills/____/SKILL.md
- [ ] tools/script_lint.py (if it is a word)
- [{'x' if a.type != 'preference' else ' '}] learnings/MISTAKES.md
- [ ] learnings/CONCEPTS.md (that concept)
""")
if a.type != "preference":
    append_row("learnings/MISTAKES.md", f"| {today} | {cell(a.who)} | {cell(a.job)} | {cell(a.bad)} | {cell(a.good)} ({status}) |")
else:
    append_row("learnings/PATTERNS.md", f"| {today} | {cell(a.who)} | {cell(a.line)} | Preference: {cell(a.good)} | {cell(a.said)} |")
append_row(f"learnings/lines/{a.line}.md", f"- {today} {a.who} ({a.job}): BAD {cell(a.bad)} -> GOOD {cell(a.good)} [{status}]",
           header=f"# Learnings: {a.line}\n\n")
if status == "rule":
    n = next_no("RULES.md"); append_row("RULES.md", f"| {n} | {today}, {cell(a.who)}: {cell(a.said)[:90]} | {cell(a.bad)} | {cell(a.good)} |")
    print(f"RULES.md #{n} added")
elif status == "proposed":
    n = next_no("RULES-PROPOSED.md"); append_row("RULES-PROPOSED.md", f"| P{n} | {today} | {cell(a.who)} | {cell(a.said)[:90]} | {cell(a.bad)} | {cell(a.good)} | proposed |")
    print(f"RULES-PROPOSED.md P{n} added (owner must approve)")
print("wrote", f.relative_to(R))
