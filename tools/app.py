#!/usr/bin/env python3
"""The review app. Local server, no dependencies.   python3 tools/app.py [port]   then open http://localhost:8765

Shows every job card (jobs/*.card.json) with its videos (app_media/<JOB>/), lets people Approve / Fix / Reject,
add hooks to the hook bank, file feedback, and read the rules. Decisions and notes are written into the repo
(jobs/<JOB>.decisions.json, feedback/, learnings/, RULES*.md), so `bash tools/sync.sh` shares them with the team.
"""
import json, os, re, subprocess, sys, pathlib, datetime, mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, unquote
R = pathlib.Path(__file__).resolve().parent.parent
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765

def git_name():
    return subprocess.run(["git", "config", "user.name"], cwd=R, capture_output=True, text=True).stdout.strip()
def jload(p, d=None):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d
def frontmatter(p):
    t = p.read_text(encoding="utf-8", errors="ignore"); m = re.match(r"---\n(.*?)\n---\n(.*)", t, re.S)
    fm = {}
    if m:
        for l in m.group(1).splitlines():
            if ":" in l: k, v = l.split(":", 1); fm[k.strip()] = v.strip()
        body = m.group(2)
    else: body = t
    sec = lambda h: (re.search(r"## " + re.escape(h) + r"[^\n]*\n(.*?)(?=\n## |\Z)", body, re.S) or [None, ""])[1].strip().lstrip("> ").strip()
    fm.update(said=sec("What they said"), bad=sec("What was wrong"), good=sec("What good looks like"), file=str(p.relative_to(R)))
    return fm
def state():
    cards = sorted((jload(p, {}) for p in (R / "jobs").glob("*.card.json")), key=lambda j: j.get("made", ""), reverse=True)
    dec = {p.name.split(".")[0]: jload(p, {}) for p in (R / "jobs").glob("*.decisions.json")}
    fb = sorted((frontmatter(p) for p in (R / "feedback").glob("*/2*.md")), key=lambda f: f.get("date", ""), reverse=True)
    lines = [{"id": j.get("id"), "name": j.get("name")} for j in (jload(p, {}) for p in sorted((R / "lines").glob("*.json"))) if j.get("id") and j.get("id") != "my-line"]
    cfg = jload(R / "app" / "config.json", {"owner": "", "people": []})
    rd = lambda n: (R / n).read_text(encoding="utf-8") if (R / n).exists() else ""
    return dict(cards=cards, decisions=dec, hooks=jload(R / "hooks" / "hook_bank.json", {"hooks": []})["hooks"], feedback=fb, lines=lines,
                config=cfg, me=git_name(), rules=rd("RULES.md"), proposed=rd("RULES-PROPOSED.md"), patterns=rd("learnings/PATTERNS.md"))
def run(args):
    r = subprocess.run([sys.executable, *args], cwd=R, capture_output=True, text=True)
    return {"ok": r.returncode == 0, "out": (r.stdout + r.stderr).strip()}

def post(path, b):
    if path == "/api/decision":
        job, item, who, d, note = b["job"], b["item"], b["who"], b["decision"], b.get("note", "").strip()
        p = R / "jobs" / f"{job}.decisions.json"; cur = jload(p, {})
        cur[item] = {"decision": d, "who": who, "note": note, "at": datetime.datetime.now().isoformat(timespec="minutes")}
        json.dump(cur, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        out = {"ok": True, "out": "saved"}
        if d in ("fix", "reject") and note:
            card = jload(R / "jobs" / f"{job}.card.json", {})
            owner = b.get("scope") == "future" and who == state()["config"].get("owner")
            args = ["tools/feedback_new.py", "--who", who, "--job", job, "--line", card.get("line", "all"), "--made-by", card.get("made_by", ""),
                    "--product", card.get("product", ""), "--said", f"[{item}] {note}", "--bad", f"{item}: {note}", "--good", b.get("good", note),
                    "--type", "rule" if b.get("scope") == "future" else "fix-only"]
            if owner: args.append("--rule")
            out = run(args)
        return out
    if path == "/api/hook":
        a = ["tools/hook_bank.py", "add", "--line", b["line"], "--on-screen", b["on_screen"], "--parent", b.get("parent") or "none",
             "--source", b.get("source") or "ours"]
        for k, f in (("spoken", "--spoken"), ("ad", "--ad"), ("note", "--note")):
            if b.get(k): a += [f, b[k]]
        return run(a)
    if path == "/api/hook_result":
        a = ["tools/hook_bank.py", "result", b["id"]]
        for k, f in (("window", "--window"), ("purchases", "--purchases"), ("cpa", "--cpa"), ("ctr", "--ctr"), ("hook_rate", "--hook-rate"), ("spend", "--spend")):
            if str(b.get(k, "")).strip(): a += [f, str(b[k])]
        return run(a)
    if path == "/api/feedback":
        a = ["tools/feedback_new.py", "--who", b["who"], "--job", b.get("job") or "general", "--line", b.get("line") or "all", "--said", b["said"],
             "--bad", b["bad"], "--good", b["good"], "--type", b.get("type", "rule")]
        if b.get("rule") and b["who"] == state()["config"].get("owner"): a.append("--rule")
        return run(a)
    return {"ok": False, "out": "unknown endpoint"}

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, body, ctype="application/json", extra=None):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        u = urlparse(self.path).path
        if u == "/api/state": return self.send(200, json.dumps(state(), ensure_ascii=False).encode())
        if u in ("/", "/index.html"): return self.send(200, (R / "app" / "index.html").read_bytes(), "text/html; charset=utf-8")
        if u.startswith("/media/"):
            f = (R / "app_media" / unquote(u[7:])).resolve()
            if not str(f).startswith(str((R / "app_media").resolve())) or not f.is_file(): return self.send(404, b"not found", "text/plain")
            data = f.read_bytes(); ct = mimetypes.guess_type(str(f))[0] or "application/octet-stream"; rng = self.headers.get("Range")
            m = re.match(r"bytes=(\d*)-(\d*)", rng or "")
            if m:
                s = int(m.group(1) or 0); e = int(m.group(2)) if m.group(2) else len(data) - 1; e = min(e, len(data) - 1)
                return self.send(206, data[s:e + 1], ct, {"Content-Range": f"bytes {s}-{e}/{len(data)}", "Accept-Ranges": "bytes"})
            return self.send(200, data, ct, {"Accept-Ranges": "bytes"})
        self.send(404, b"not found", "text/plain")
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        try: res = post(urlparse(self.path).path, json.loads(self.rfile.read(n) or b"{}"))
        except Exception as e: res = {"ok": False, "out": f"error: {e}"}
        self.send(200, json.dumps(res, ensure_ascii=False).encode())

if __name__ == "__main__":
    print(f"Review app: http://localhost:{PORT}   (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
