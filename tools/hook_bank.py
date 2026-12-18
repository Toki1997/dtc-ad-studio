#!/usr/bin/env python3
"""The hook bank (hooks/hook_bank.json).

  python3 tools/hook_bank.py add --line <id> --on-screen "TEXT|LINE 2" [--spoken "..."] --parent <hook id|none> [--ad "<ad name>"] [--source ours|competitor:<brand>] [--note "..."]
  python3 tools/hook_bank.py result <hook id> [--window "Nov 1-Dec 6"] [--purchases N] [--cpa X] [--ctr X] [--hook-rate X] [--spend X]
  python3 tools/hook_bank.py list [--line <id>] [--top N] [--source ours]
  python3 tools/hook_bank.py show <hook id>
Every hook has a parent (use "none" only for a first-of-its-kind hook). Ids look like DP-001 (initials of the line + counter).
"""
import json, sys, pathlib, argparse
P = pathlib.Path(__file__).resolve().parent.parent / "hooks" / "hook_bank.json"
def load(): return json.load(open(P, encoding="utf-8"))
def save(d): json.dump(d, open(P, "w", encoding="utf-8"), indent=2, ensure_ascii=False); open(P, "a").write("\n")
def prefix(line): return "".join(w[0] for w in line.replace("_", "-").split("-") if w).upper() or "H"
def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("add"); a.add_argument("--line", required=True); a.add_argument("--on-screen", required=True)
    a.add_argument("--spoken", default=""); a.add_argument("--parent", required=True); a.add_argument("--ad", default="")
    a.add_argument("--source", default="ours"); a.add_argument("--note", default="")
    r = sp.add_parser("result"); r.add_argument("id"); r.add_argument("--window", default="")
    for k in ("purchases", "cpa", "ctr", "hook-rate", "spend"): r.add_argument("--" + k, type=float)
    l = sp.add_parser("list"); l.add_argument("--line"); l.add_argument("--top", type=int); l.add_argument("--source")
    s = sp.add_parser("show"); s.add_argument("id")
    n = ap.parse_args(); d = load(); hs = d["hooks"]; by = {h["id"]: h for h in hs}
    if n.cmd == "add":
        parent = None if n.parent.lower() == "none" else n.parent
        if parent and parent not in by: sys.exit(f"parent {parent} not in the bank (use none for a first-of-its-kind hook)")
        pre = prefix(n.line); k = 1 + sum(1 for h in hs if h["id"].startswith(pre + "-"))
        h = {"id": f"{pre}-{k:03d}", "line": n.line, "source": n.source, "ad": n.ad, "on_screen": n.on_screen,
             "spoken": n.spoken, "parent": parent, "note": n.note, "results": {}}
        hs.append(h); save(d); print("added", h["id"])
    elif n.cmd == "result":
        if n.id not in by: sys.exit("no such hook")
        res = by[n.id].setdefault("results", {})
        for k in ("window",): 
            if getattr(n, k): res[k] = getattr(n, k)
        for k in ("purchases", "cpa", "ctr", "hook_rate", "spend"):
            v = getattr(n, k); 
            if v is not None: res[k] = int(v) if k == "purchases" else v
        save(d); print("updated", n.id, res)
    elif n.cmd == "list":
        rows = [h for h in hs if (not n.line or h["line"] == n.line) and (not n.source or h["source"].startswith(n.source))]
        if n.top: rows = sorted(rows, key=lambda h: -(h.get("results", {}).get("purchases") or 0))[: n.top]
        for h in rows:
            r = h.get("results", {}); print(f'{h["id"]:9} {h["line"]:18} {h["on_screen"].replace(chr(10), " / ")[:46]:46} parent={h["parent"] or "-":8} buys={r.get("purchases", "-")} cpa={r.get("cpa", "-")} ctr={r.get("ctr", "-")}')
        print(f"{len(rows)} hooks")
    else:
        if n.id not in by: sys.exit("no such hook")
        print(json.dumps(by[n.id], indent=2, ensure_ascii=False))
if __name__ == "__main__": main()
