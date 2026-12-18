#!/usr/bin/env python3
"""Build finished UGC ads (spoken hook + VO body + low music + kinetic text + smooth transitions)
from one config file. Product-agnostic: every product line uses the same builder, only the config changes.

  uv run -q --with pillow python tools/adkit/build_ad.py jobs/DP-201.ad.json            # every hook
  uv run -q --with pillow python tools/adkit/build_ad.py jobs/DP-201.ad.json --hooks 1,2  # some hooks
  ... --body-only        body parts + full body (no hook, no VO), for the body review stage
  ... --frames 3.4,8,21  render text frames only (fr/ folder) to check the text design fast
  ... --export           also copy finals to the export folder (names: <Mon D>_<Product>_<Maker>_Hook <n>.mp4)

Config format: tools/adkit/README.md. All paths in the config are relative to config["workdir"]
(default renders/<job>/). Output: <workdir>/<out_dir>/<job>_H<n>.mp4 (9:16, 30 fps, -14 LUFS).
"""
import subprocess, os, sys, math, random, json, shutil, argparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ap = argparse.ArgumentParser()
ap.add_argument("config"); ap.add_argument("--hooks", default="all")
ap.add_argument("--body-only", action="store_true"); ap.add_argument("--frames", default="")
ap.add_argument("--export", action="store_true"); ap.add_argument("--hook-for-frames", default="")
A = ap.parse_args()

CFG_PATH = os.path.abspath(A.config)
C = json.load(open(CFG_PATH))
JOB = C["job"]
WD = os.path.join(ROOT, C.get("workdir", f"renders/{JOB}"))
os.chdir(WD)
W, H = C.get("size", [720, 1280]); FPS = C.get("fps", 30)
OUT = C.get("out_dir", "out"); os.makedirs(OUT, exist_ok=True); os.makedirs("adkit_tmp", exist_ok=True)
TH = C.get("theme", {})
FONT = TH.get("font", "/System/Library/Fonts/Supplemental/Impact.ttf")
SMALL_FONT = TH.get("small_font", "/System/Library/Fonts/Supplemental/Arial.ttf")
if not os.path.isabs(FONT): FONT = os.path.join(ROOT, FONT)
if not os.path.isabs(SMALL_FONT): SMALL_FONT = os.path.join(ROOT, SMALL_FONT)
MAIN = tuple(TH.get("main", [255, 255, 255])); ACC = tuple(TH.get("accent", [255, 84, 140]))
GLOW = tuple(TH.get("glow", [70, 170, 255])); STROKE = tuple(TH.get("stroke", [12, 10, 30]))
BADGE = tuple(TH.get("badge", [236, 38, 84]))
BTN_A = tuple(TH.get("button_from", [40, 120, 255])); BTN_B = tuple(TH.get("button_to", [150, 70, 255]))

def run(cmd): subprocess.run(cmd, check=True)
def dur_of(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout.strip())

# ---------------- timeline ----------------
B = C["body"]
CL = B.get("clips_dir", "clips")
SHOTS = [dict(part=s[0], clip=s[1], start=float(s[2]), dur=float(s[3]), speed=float(s[4]) if len(s) > 4 else 1.0)
         for s in B["shots"]]
PART_TR = {k: tuple(v) for k, v in B.get("part_transitions", {}).items()}
INNER_TR = [tuple(x) for x in B.get("inner_transitions", [["fade", 0.10], ["smoothleft", 0.14], ["fade", 0.10], ["smoothright", 0.14]])]
FIRST_TR = tuple(B.get("first_transition", ["wipeleft", 0.15]))
VO = C.get("vo", {}); MUS = C.get("music", {}); SFX = C.get("sfx", {})

def plan(hook):
    items = []
    if hook: items.append(dict(part="hook", file=hook["file"], start=float(hook.get("start", 0)), out=float(hook["dur"]), speed=1.0))
    for s in SHOTS:
        items.append(dict(part=s["part"], file=f"{CL}/{s['clip']}.mp4", start=s["start"], out=s["dur"] * s["speed"], speed=s["speed"]))
    L = items[0]["out"]; starts = [0.0]; trs = [None]
    for i in range(1, len(items)):
        if hook and i == 1: tr = FIRST_TR
        elif items[i]["part"] != items[i - 1]["part"]: tr = PART_TR.get(items[i]["part"], ("fade", 0.15))
        else: tr = INNER_TR[(i - 1) % len(INNER_TR)]
        trs.append(tr); starts.append(L - tr[1]); L += items[i]["out"] - tr[1]
    return items, starts, trs, L

def build_picture(items, trs, tail, out):
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for it in items:
        cmd += ["-ss", str(it["start"]), "-t", f"{it['out'] / it['speed'] + (0.3 if it['part'] != 'hook' else 0):.3f}", "-i", it["file"]]
    f = []
    for i, it in enumerate(items):
        extra = f",tpad=stop_mode=clone:stop_duration={tail + 0.2:.3f}" if i == len(items) - 1 and tail > 0 else ""
        f.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,format=yuv420p,"
                 f"setpts={it['speed']}*(PTS-STARTPTS),trim=duration={it['out']:.3f}{extra},setpts=PTS-STARTPTS[v{i}]")
    cur = "v0"; L = items[0]["out"]
    for i in range(1, len(items)):
        name, d = trs[i]
        f.append(f"[{cur}][v{i}]xfade=transition={name}:duration={d}:offset={L - d:.3f}[x{i}]")
        cur = f"x{i}"; L += items[i]["out"] - d
    cmd += ["-filter_complex", ";".join(f), "-map", f"[{cur}]", "-r", str(FPS), "-c:v", "libx264", "-crf", "16",
            "-preset", "fast", "-pix_fmt", "yuv420p", out]
    run(cmd)

# ---------------- audio ----------------
def has_audio(path):
    return bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", path],
                               capture_output=True, text=True).stdout.strip())

def build_audio(hook, TB, VO_T0, TOTAL, part_starts, events, out, items=(), starts=()):
    ins, f, labels = [], [], []
    def add(path): ins.extend(["-i", path]); return len(ins) // 2 - 1
    BA = C.get("body_audio", {})
    if BA.get("volume", 0) > 0:
        # the clips' own sound (ingots clinking, paper, room tone) under each shot, short fades so cuts don't click
        for j, (it, st) in enumerate(zip(items, starts)):
            if it["part"] == "hook" or not has_audio(it["file"]): continue
            k = add(it["file"]); src = it["out"] / it["speed"]; ms = int(st * 1000)
            tempo = f",atempo={max(0.5, 1 / it['speed']):.4f}" if it["speed"] != 1 else ""
            f.append(f"[{k}:a]atrim={it['start']}:{it['start'] + src:.3f},asetpts=PTS-STARTPTS{tempo},aresample=44100,aformat=channel_layouts=stereo,"
                     f"afade=t=in:d=0.05,afade=t=out:st={max(it['out'] - 0.12, 0):.3f}:d=0.12,volume={BA['volume']},adelay={ms}|{ms}[ba{j}]")
            labels.append(f"ba{j}")
    if hook:
        k = add(hook["file"]); hd = float(hook["dur"])
        f.append(f"[{k}:a]atrim={hook.get('start', 0)}:{float(hook.get('start', 0)) + hd - 0.05},asetpts=PTS-STARTPTS,"
                 f"afade=t=out:st={hd - 0.12}:d=0.07,aresample=44100,aformat=channel_layouts=stereo,volume={hook.get('volume', 1.0)}[hk]")
        labels.append("hk")
    if VO.get("file"):
        k = add(VO["file"]); ms = int(VO_T0 * 1000)
        f.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo,volume={VO.get('volume', 1.0)},adelay={ms}|{ms},asplit=2[vo1][vokey]")
        labels.append("vo1")
    if MUS.get("file"):
        k = add(MUS["file"]); start = max(TB - 0.1, 0) if hook else 0; L = TOTAL - start
        ms = int(start * 1000)
        chain = (f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{L + 0.2:.2f},afade=t=in:st=0:d=0.8,"
                 f"afade=t=out:st={max(L - 1.2, 0):.2f}:d=1.2,volume={MUS.get('volume', 0.55)},adelay={ms}|{ms}")
        if VO.get("file") and MUS.get("duck", True):
            f.append(chain + "[mus]"); f.append("[mus][vokey]sidechaincompress=threshold=0.03:ratio=9:attack=15:release=450[musd]")
        else:
            f.append(chain + "[musd]")
            if VO.get("file"): f.append("[vokey]anullsink")
        labels.append("musd")
    elif VO.get("file"): f.append("[vokey]anullsink")
    if SFX.get("whoosh"):
        k = add(SFX["whoosh"])
        pts = [part_starts[p] for p in part_starts if p != "hook"] if hook else [part_starts[p] for p in list(part_starts)[1:]]
        for j, t in enumerate(pts):
            ms = int(max(t - 0.15, 0) * 1000)
            f.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo,volume={SFX.get('whoosh_vol', 0.55)},adelay={ms}|{ms}[w{j}]"); labels.append(f"w{j}")
    if SFX.get("click"):
        k = add(SFX["click"])
        for j, e in enumerate(e for e in events if e["kind"] in ("slash", "pop", "glitch", "price", "cta")):
            ms = int(e["t0"] * 1000)
            f.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo,volume={SFX.get('click_vol', 0.35)},adelay={ms}|{ms}[k{j}]"); labels.append(f"k{j}")
    f.append("".join(f"[{l}]" for l in labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,atrim=0:{TOTAL:.2f},"
             f"loudnorm=I={C.get('loudness', -14)}:TP=-1.5:LRA=9[out]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(f), "-map", "[out]", "-ar", "44100", out])

# ---------------- kinetic text ----------------
FC = {}
FONT_INDEX = int(TH.get("font_index", 0)); LH = float(TH.get("line_height", 1.08))
def font(sz, path=None):
    key = (sz, path or FONT)
    if key not in FC: FC[key] = ImageFont.truetype(path or FONT, sz, index=FONT_INDEX if (path or FONT) == FONT else 0)
    return FC[key]
def ease_out_back(x, s=1.9):
    x = max(0, min(1, x)); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def clamp(x): return max(0.0, min(1.0, x))

def tokens(line):
    parts, buf, hl = [], "", False
    for ch in line:
        if ch in "[]":
            parts += [(w, hl) for w in buf.split(" ") if w]; buf = ""; hl = ch == "["
        else: buf += ch
    return parts + [(w, hl) for w in buf.split(" ") if w]

def word_layers(text, size, y, main=None, hi=None, glow=None):
    main = main or MAIN; hi = hi or ACC; glow = glow or GLOW
    lines = text.split("|"); f = font(size); lh = int(size * LH); y0 = y - lh * len(lines) // 2; out = []
    for li, line in enumerate(lines):
        parts = tokens(line); sp = f.getlength(" "); widths = [f.getlength(w) for w, _ in parts]
        x = (W - (sum(widths) + sp * (len(parts) - 1))) / 2; ly = y0 + li * lh
        for (w, h), wd in zip(parts, widths):
            col = hi if h else main; pad = 40
            img = Image.new("RGBA", (int(wd) + 2 * pad, lh + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
            gl = Image.new("RGBA", img.size, (0, 0, 0, 0)); gcol = (*(hi if h else glow), 255)
            ImageDraw.Draw(gl).text((pad, pad), w, font=f, fill=gcol, stroke_width=max(4, size // 10), stroke_fill=gcol)
            img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(size / 7)))
            d.text((pad, pad + 3), w, font=f, fill=(0, 0, 0, 150), stroke_width=max(5, size // 9), stroke_fill=(0, 0, 0, 150))
            d.text((pad, pad), w, font=f, fill=(*col, 255), stroke_width=max(4, size // 11), stroke_fill=(*STROKE, 255))
            out.append(dict(word=w, img=img, x=x - pad, y=ly - pad, cx=x + wd / 2, cy=ly + lh / 2, wd=wd, line=li))
            x += wd + sp
    return out

def paste(cv, img, scale=1.0, alpha=1.0, rot=0.0, anchor=(0, 0)):
    if alpha <= 0.01 or scale <= 0.01: return
    im = img
    if scale != 1.0 or rot:
        im = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.BILINEAR)
        if rot: im = im.rotate(rot, expand=True, resample=Image.BILINEAR)
    if alpha < 1.0: im = Image.merge("RGBA", (*im.split()[:3], im.split()[3].point(lambda v: int(v * alpha))))
    cv.alpha_composite(im, (int(round(anchor[0] - im.width / 2)), int(round(anchor[1] - im.height / 2))))

def rgb_split(img, off):
    r, g, b, a = img.split()
    a2 = ImageChops.lighter(a, ImageChops.lighter(ImageChops.offset(a, off, 0), ImageChops.offset(a, -off, 0)))
    return Image.merge("RGBA", (ImageChops.offset(r, off, 0), g, ImageChops.offset(b, -off, 0), a2))

def star(cv, cx, cy, r, alpha):
    if alpha <= 0.02: return
    lay = Image.new("RGBA", (int(r * 4), int(r * 4)), (0, 0, 0, 0)); c = r * 2
    ImageDraw.Draw(lay).polygon([(c, c - r * 1.6), (c + r * .22, c - r * .22), (c + r * 1.6, c), (c + r * .22, c + r * .22),
                                 (c, c + r * 1.6), (c - r * .22, c + r * .22), (c - r * 1.6, c), (c - r * .22, c - r * .22)],
                                fill=(255, 255, 255, int(255 * alpha)))
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.6)), (int(cx - c), int(cy - c)))

def slash_line(cv, x, y0, y1, alpha):
    if alpha <= 0.02: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).line([(x + 26, y0), (x - 26, y1)], fill=(255, 255, 255, int(255 * alpha)), width=5)
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(9))); cv.alpha_composite(lay)

def pill(w, h, r, fill_fn, glow_col, outline=(255, 255, 255, 255), pad=40):
    b = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    g = Image.new("RGBA", b.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((pad, pad, pad + w, pad + h), r, fill=(*glow_col, 255))
    b.alpha_composite(g.filter(ImageFilter.GaussianBlur(16)))
    body = Image.new("RGBA", (w, h)); bd = ImageDraw.Draw(body)
    for x in range(w): bd.line([(x, 0), (x, h)], fill=(*fill_fn(x / w), 255))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    b.paste(body, (pad, pad), m); ImageDraw.Draw(b).rounded_rectangle((pad, pad, pad + w, pad + h), r, outline=outline, width=5)
    return b

PRE = {}
def prep(ev):
    k = id(ev)
    if k in PRE: return PRE[k]
    kind = ev["kind"]
    if kind in ("slash", "pop", "glitch"):
        PRE[k] = dict(words=word_layers(ev["text"], ev.get("size", 64), ev.get("y", 930)))
    elif kind == "price":
        y = ev.get("y", 1010)
        P = dict(old=word_layers("[" + ev["old"] + "]", 54, y - 130, main=(220, 220, 230), hi=(200, 200, 215), glow=(120, 120, 150))[0] if ev.get("old") else None,
                 new=word_layers(ev["new"], 150, y)[0], y=y)
        if ev.get("badge"):
            f = font(62); tw = f.getlength(ev["badge"]); bw = int(tw + 70)
            b = pill(bw, 92, 24, lambda t: BADGE, BADGE)
            ImageDraw.Draw(b).text((40 + (bw - tw) / 2, 40 + 10), ev["badge"], font=f, fill=(255, 255, 255), stroke_width=3, stroke_fill=(120, 0, 40, 255))
            P["badge"] = b
        PRE[k] = P
    elif kind == "cta":
        label = ev.get("label", "SHOP NOW"); f = font(70); tw = f.getlength(label); bw = int(tw + 140); bh = 120
        lerp = lambda t: tuple(int(a + (b - a) * t) for a, b in zip(BTN_A, BTN_B))
        b = pill(bw, bh, 60, lerp, GLOW); d = ImageDraw.Draw(b)
        d.text((40 + (bw - tw) / 2 - 24, 40 + 22), label, font=f, fill=(255, 255, 255), stroke_width=3, stroke_fill=(10, 30, 90, 255))
        ax = 40 + (bw + tw) / 2 - 6; ay = 40 + bh / 2; d.polygon([(ax, ay - 22), (ax + 34, ay), (ax, ay + 22)], fill=(255, 255, 255))
        sh = Image.new("RGBA", (60, bh + 20), (255, 255, 255, 0)); sd = ImageDraw.Draw(sh)
        for x in range(60): sd.line([(x, 0), (x, bh + 20)], fill=(255, 255, 255, int(110 * math.sin(math.pi * x / 60))))
        mm = Image.new("L", b.size, 0); ImageDraw.Draw(mm).rounded_rectangle((40, 40, 40 + bw, 40 + bh), 60, fill=255)
        P = dict(btn=b, shim=sh.rotate(-14, expand=True, resample=Image.BILINEAR), mask=mm, y=ev.get("y", 1020))
        P["sub"] = word_layers("[" + ev["url"] + "]", 54, P["y"] + 115, hi=MAIN) if ev.get("url") else []
        if ev.get("legal"):
            lf = font(17, SMALL_FONT); l = Image.new("RGBA", (W, 30), (0, 0, 0, 0)); tw = lf.getlength(ev["legal"])
            ImageDraw.Draw(l).text(((W - tw) / 2, 4), ev["legal"], font=lf, fill=(255, 255, 255, 230), stroke_width=2, stroke_fill=(0, 0, 0, 200))
            P["legal"] = l
        PRE[k] = P
    return PRE[k]

def render(t, events):
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for ev in events:
        if not (ev["t0"] - 0.01 <= t <= ev["t1"] + 0.001): continue
        lt = t - ev["t0"]; rem = ev["t1"] - t; P = prep(ev); kind = ev["kind"]
        ex = clamp(1 - rem / 0.16) if ev.get("exit", True) else 0.0; ea = 1 - ex; es = 1 + 0.10 * ex
        if kind in ("slash", "pop", "glitch"):
            ws = P["words"]; xmin = min(w["x"] + 40 for w in ws); xmax = max(w["x"] + 40 + w["wd"] for w in ws)
            cy = sum(w["cy"] for w in ws) / len(ws); ld = ev.get("line_delays", [])
            for i, w in enumerate(ws):
                if kind == "pop": delay = 0.07 * i
                elif kind == "slash": delay = max(0, (w["cx"] - xmin) / max(1, xmax - xmin)) * 0.22
                else: delay = 0.05 * i
                if w["line"] < len(ld) and ld[w["line"]]:
                    first = min(j for j, x in enumerate(ws) if x["line"] == w["line"]); delay = ld[w["line"]] + 0.06 * (i - first)
                p = (lt - delay) / 0.24
                if p <= 0: continue
                sc = 0.35 + 0.65 * ease_out_back(p) if kind != "slash" else 1.0 + 0.35 * (1 - ease_out_back(p, 1.2))
                img = w["img"]
                if kind in ("glitch", "slash") and lt - delay < 0.22:
                    img = rgb_split(img, int(10 * (1 - (lt - delay) / 0.22)) * (1 if int(lt * 30) % 2 == 0 else -1))
                if kind == "glitch" and int(t * 30) % 11 == 0 and lt > 0.3: img = rgb_split(img, 5)
                fl = math.sin(lt * 3.2 + i) * 2.0
                paste(cv, img, scale=sc * es, alpha=clamp(p * 3) * ea, anchor=(w["cx"], w["cy"] + fl))
            if kind == "slash" and lt < 0.32:
                slash_line(cv, xmin - 30 + (xmax - xmin + 60) * clamp(lt / 0.28), cy - 70, cy + 70, 1 - clamp((lt - 0.22) / 0.1))
            if kind in ("pop", "slash") and ev.get("sparkles", True):
                rnd = random.Random(int(ev["t0"] * 100))
                for s in range(5):
                    bx = rnd.uniform(xmin - 10, xmax + 10); by = cy + rnd.uniform(-70, 70); ph = rnd.uniform(0, 1.2)
                    q = ((lt - 0.15 - ph * 0.6) % 0.9) / 0.9
                    if lt > 0.15: star(cv, bx, by, 5 + 4 * math.sin(math.pi * q), math.sin(math.pi * q) * ea)
        elif kind == "price":
            o, n = P["old"], P["new"]
            if o:
                paste(cv, o["img"], alpha=clamp(lt / 0.2) * ea, anchor=(o["x"] + o["img"].width / 2, o["y"] + o["img"].height / 2))
                sp = clamp((lt - 0.25) / 0.18)
                if sp > 0:
                    x0 = o["cx"] - o["wd"] / 2 - 6; yy = o["cy"] + 4
                    ImageDraw.Draw(cv).line([(x0, yy + 8), (x0 + (o["wd"] + 12) * sp, yy - 8)], fill=(255, 70, 100, int(255 * ea)), width=7)
            q = (lt - 0.40) / 0.26
            if q > 0: paste(cv, n["img"], scale=(0.3 + 0.7 * ease_out_back(q)) * (1 + 0.04 * math.sin(lt * 6)), alpha=clamp(q * 3) * ea, anchor=(n["cx"], n["cy"]))
            r = (lt - 0.65) / 0.22
            if r > 0 and P.get("badge"): paste(cv, P["badge"], scale=(0.2 + 0.8 * ease_out_back(r, 2.4)) * es, alpha=clamp(r * 3) * ea, rot=-5 * (1 - clamp(r)) - 3, anchor=(W / 2, P["y"] + 125))
            if q > 0:
                rnd = random.Random(7)
                for s in range(6):
                    bx = rnd.uniform(110, W - 110); by = rnd.uniform(P["y"] - 60, P["y"] + 60); ph = rnd.uniform(0, 1); qq = ((lt - ph) % 0.8) / 0.8
                    star(cv, bx, by, 5 + 4 * math.sin(math.pi * qq), math.sin(math.pi * qq) * ea)
        elif kind == "cta":
            b = P["btn"]; p = clamp(lt / 0.25); bi = b.copy(); ph = (lt * 1.1) % 1.6
            if ph < 1.0:
                tmp = Image.new("RGBA", b.size, (0, 0, 0, 0)); tmp.paste(P["shim"], (int(-80 + b.width * ph), 20), P["shim"])
                tmp.putalpha(ImageChops.multiply(tmp.split()[3], P["mask"])); bi.alpha_composite(tmp)
            paste(cv, bi, scale=(0.4 + 0.6 * ease_out_back(p)) * (1 + 0.035 * math.sin(lt * 7)), alpha=clamp(p * 3), anchor=(W / 2, P["y"]))
            for w in P["sub"]:
                q = clamp((lt - 0.2) / 0.2); paste(cv, w["img"], alpha=q, anchor=(w["x"] + w["img"].width / 2, w["y"] + w["img"].height / 2 - 10 * (1 - q)))
            if P.get("legal") and lt > 0.5: paste(cv, P["legal"], alpha=clamp((lt - 0.5) / 0.3), anchor=(W / 2, H - 45))
    return cv

def make_events(hook, TB, VO_T0, TOTAL):
    ev = []
    if hook and hook.get("text"):
        hs = C.get("hook_text", {})
        ev.append(dict(t0=0.05, t1=float(hook["dur"]) - 0.02, kind=hs.get("kind", "glitch"), text=hook["text"], y=hs.get("y", 120), size=hook.get("size", hs.get("size", 58))))
    for e in C.get("text", []):
        e = dict(e); base = VO_T0 if e.pop("clock", "vo") == "vo" else (TB if hook else 0)
        e["t0"] = base + float(e.pop("t0")); t1 = e.pop("t1", None)
        e["t1"] = TOTAL if t1 is None else base + float(t1); ev.append(e)
    return ev

def overlay(base, mix, events, TOTAL, out):
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", base, "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if mix: cmd += ["-i", mix]
    cmd += ["-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]", "-map", "[v]"]
    if mix: cmd += ["-map", "2:a", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-crf", "17", "-preset", "medium", "-movflags", "+faststart", "-t", f"{TOTAL:.3f}", out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE); blank = Image.new("RGBA", (W, H), (0, 0, 0, 0)).tobytes()
    for i in range(int(TOTAL * FPS)):
        t = i / FPS
        pr.stdin.write(render(t, events).tobytes() if any(e["t0"] - 0.01 <= t <= e["t1"] + 0.001 for e in events) else blank)
    pr.stdin.close(); pr.wait()
    if pr.returncode: sys.exit(f"overlay failed for {out}")

def build_hook(hook):
    items, starts, trs, body_end = plan(hook)
    TB = starts[1]; VO_T0 = TB + float(VO.get("offset", 0.2))
    vlen = dur_of(VO["file"]) if VO.get("file") else 0
    TOTAL = max(body_end, VO_T0 + vlen + float(VO.get("tail", 1.0))); tail = TOTAL - body_end
    part_starts = {}
    for it, st in zip(items, starts): part_starts.setdefault(it["part"], st)
    events = make_events(hook, TB, VO_T0, TOTAL)
    n = hook["n"]; tag = f"adkit_tmp/H{n}"
    print(f"H{n}: hook 0-{hook['dur']}, VO {VO_T0:.2f}-{VO_T0 + vlen:.2f}, total {TOTAL:.2f} s, parts " + ", ".join(f"{k} {v:.2f}" for k, v in part_starts.items()))
    build_picture(items, trs, tail, f"{tag}_base.mp4")
    build_audio(hook, TB, VO_T0, TOTAL, part_starts, events, f"{tag}_mix.wav", items, starts)
    out = f"{OUT}/{JOB}_H{n}.mp4"; overlay(f"{tag}_base.mp4", f"{tag}_mix.wav", events, TOTAL, out)
    return out

def build_body_only():
    parts = {}
    for s in SHOTS: parts.setdefault(s["part"], []).append(s)
    outs = []
    for p in list(parts) + ["full"]:
        global_shots = SHOTS if p == "full" else parts[p]
        items = [dict(part=s["part"], file=f"{CL}/{s['clip']}.mp4", start=s["start"], out=s["dur"] * s["speed"], speed=s["speed"]) for s in global_shots]
        trs = [None] + [INNER_TR[(i - 1) % len(INNER_TR)] if items[i]["part"] == items[i - 1]["part"] else PART_TR.get(items[i]["part"], ("fade", 0.15)) for i in range(1, len(items))]
        out = f"{OUT}/{JOB}_body_{p}.mp4"; build_picture(items, trs, 0, out); outs.append(out)
    print("\n".join(outs))

if A.frames:
    hooks = C.get("hooks", []); hook = next((h for h in hooks if str(h["n"]) == (A.hook_for_frames or str(hooks[0]["n"]))), None) if hooks else None
    items, starts, trs, body_end = plan(hook); TB = starts[1] if hook else 0; VO_T0 = TB + float(VO.get("offset", 0.2))
    TOTAL = max(body_end, VO_T0 + (dur_of(VO["file"]) if VO.get("file") else 0) + float(VO.get("tail", 1.0)))
    events = make_events(hook, TB, VO_T0, TOTAL); os.makedirs("fr", exist_ok=True)
    for t in [float(x) for x in A.frames.split(",")]:
        bg = Image.new("RGBA", (W, H), (40, 40, 60, 255)); bg.alpha_composite(render(t, events)); bg.convert("RGB").save(f"fr/t{t:05.2f}.jpg")
    print(f"frames in {WD}/fr"); sys.exit(0)

if A.body_only: build_body_only(); sys.exit(0)

hooks = C.get("hooks", [])
want = None if A.hooks == "all" else {s.strip() for s in A.hooks.split(",")}
done = [build_hook(h) for h in hooks if want is None or str(h["n"]) in want]
if A.export and C.get("export_dir"):
    ed = os.path.expanduser(C["export_dir"]); os.makedirs(ed, exist_ok=True)
    for f in done:
        n = f.rsplit("_H", 1)[1][:-4]; dst = os.path.join(ed, f"{C['export_name']}_Hook {n}.mp4"); shutil.copy(f, dst); print("exported", dst)
