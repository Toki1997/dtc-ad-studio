#!/usr/bin/env bash
# Checks the machine. bash tools/doctor.sh
cd "$(dirname "$0")/.."; ok=1
for t in ffmpeg ffprobe python3 uv git; do if command -v $t >/dev/null; then echo "ok      $t"; else echo "MISSING $t"; ok=0; fi; done
ffmpeg -hide_banner -filters 2>/dev/null | grep -q xfade && echo "ok      ffmpeg xfade" || { echo "MISSING ffmpeg xfade (need 6.0+)"; ok=0; }
uv run -q --with pillow python -c "import PIL; print('ok      Pillow', PIL.__version__)" || ok=0
[ -n "$(git config user.name)" ] && echo "ok      git user.name = $(git config user.name)" || echo "TODO    git config user.name \"Your name\""
grep -q "^| Brand name | |" BRAND.md && echo "TODO    fill BRAND.md"
ls lines/*.json 2>/dev/null | grep -qv _TEMPLATE || echo "TODO    add a product line: lines/<id>.json"
echo "Higgsfield: connect it in Claude (Settings, Connectors); this script cannot check it."
[ $ok = 1 ] && echo "READY" || echo "Fix the MISSING items first."
