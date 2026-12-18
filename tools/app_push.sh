#!/usr/bin/env bash
# Put videos into the review app: makes 540p review copies in app_media/<JOB>/, checks the job card, syncs.
# Usage: bash tools/app_push.sh <JOB> <video-or-image> [more files...]
# Write jobs/<JOB>.card.json first (format: app/README.md). Same file name = replaced.
set -e
cd "$(dirname "$0")/.."
JOB="${1:?usage: bash tools/app_push.sh <JOB> <files...>}"; shift
D="app_media/$JOB"; mkdir -p "$D"
for f in "$@"; do
  name=$(basename "$f"); ext=$(echo "${name##*.}" | tr A-Z a-z)
  case "$ext" in
    mp4|mov|webm|m4v)
      out="$D/${name%.*}.mp4"
      ffmpeg -nostdin -v error -y -i "$f" -vf "scale=540:960:force_original_aspect_ratio=decrease,pad=540:960:(ow-iw)/2:(oh-ih)/2,setsar=1" \
        -c:v libx264 -preset veryfast -crf 26 -c:a aac -b:a 128k -movflags +faststart "$out"
      echo "video  $out ($(du -h "$out" | cut -f1))";;
    jpg|jpeg|png|webp) cp "$f" "$D/$name"; echo "image  $D/$name";;
    *) echo "skip   $name";;
  esac
done
C="jobs/$JOB.card.json"
if [ -f "$C" ]; then
  python3 - "$JOB" <<'P'
import json, sys, pathlib
job = sys.argv[1]; j = json.load(open(f"jobs/{job}.card.json"))
assert j.get("id") == job, f"card id must be {job}"
for k in ("hero", "made_by"): assert j.get(k), f"card needs {k}"
missing = []
def paths(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k in ("video", "final") and isinstance(v, str): yield v
            else: yield from paths(v)
    elif isinstance(x, list):
        for v in x: yield from paths(v)
for p in list(paths(j)) + list(j.get("refs", [])):
    if not pathlib.Path("app_media", p.replace("media/", "", 1)).exists(): missing.append(p)
print("card ok:", j["id"], j["hero"], len(j.get("hooks", [])), "hooks")
if missing: print("WARNING files named in the card but not in app_media:", *missing, sep="\n  ")
P
else echo "NOTE: write $C (job card) so the videos show up. See app/README.md"; fi
bash tools/sync.sh "App: $JOB ($# file(s))"
