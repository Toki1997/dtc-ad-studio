#!/usr/bin/env python3
"""Quick checks before anyone sees a clip or an ad (frame by frame, loudness, speech).

  python3 tools/adkit/qc.py sheet  <video...>     contact sheet per video (4 fps, 12 frames a row) -> <video>.sheet.jpg
  python3 tools/adkit/qc.py stills <img...>       one row of stills -> stills_sheet.jpg next to the first image
  python3 tools/adkit/qc.py loud   <video...>     integrated loudness + true peak (target -14 LUFS, peak <= -1 dBFS)
  python3 tools/adkit/qc.py speech <video...>     where sound is silent (find where a spoken hook line ends)
  python3 tools/adkit/qc.py ad     <video...>     sheet (1.5 fps) + loudness + length, for finished ads

Read every sheet yourself (Read tool) before showing anything: wrong art, extra fingers, morphing,
glare bursts, wrong colours. Trim the clip to the stable part instead of regenerating when you can.
"""
import subprocess, sys, os

def sh(cmd): return subprocess.run(cmd, capture_output=True, text=True)
def dur(f): return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout.strip() or 0)

def sheet(f, fps=4, cols=12, w=150):
    out = f.rsplit(".", 1)[0] + ".sheet.jpg"; rows = max(1, int(dur(f) * fps / cols + 0.999))
    sh(["ffmpeg", "-y", "-v", "error", "-i", f, "-vf", f"fps={fps},scale={w}:-1,tile={cols}x{rows}:padding=2", "-frames:v", "1", out])
    print("sheet", out)

def loud(f):
    r = sh(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr.splitlines()
    i = [l.strip() for l in r if l.strip().startswith("I:")][-1:]; p = [l.strip() for l in r if l.strip().startswith("Peak:")][-1:]
    print(f"{os.path.basename(f)}  {dur(f):.2f} s  {' '.join(i + p)}")

def speech(f):
    r = sh(["ffmpeg", "-hide_banner", "-i", f, "-af", "silencedetect=n=-35dB:d=0.12", "-f", "null", "-"]).stderr
    starts = [l.split("silence_start: ")[1].split()[0] for l in r.splitlines() if "silence_start" in l]
    print(f"{os.path.basename(f)}  {dur(f):.2f} s  silence starts at: {', '.join(starts) or 'none'}")

cmd, files = sys.argv[1], sys.argv[2:]
if cmd == "sheet": [sheet(f) for f in files]
elif cmd == "loud": [loud(f) for f in files]
elif cmd == "speech": [speech(f) for f in files]
elif cmd == "ad": [(sheet(f, 1.5, 10, 160), loud(f)) for f in files]
elif cmd == "stills":
    out = os.path.join(os.path.dirname(files[0]) or ".", "stills_sheet.jpg"); ins = []
    for f in files: ins += ["-i", f]
    n = len(files); fl = "".join(f"[{i}]scale=330:-1[s{i}];" for i in range(n)) + "".join(f"[s{i}]" for i in range(n)) + f"hstack={n}" if n > 1 else "[0]scale=330:-1"
    sh(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fl, "-frames:v", "1", out]); print("sheet", out)
else: print(__doc__)
