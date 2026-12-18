#!/usr/bin/env python3
"""Lint a script/hook/copy file before anyone sees it.
Usage: python3 tools/script_lint.py <line-id> <file> [more files]
Fails (exit 1) on banned words: the GLOBAL list below + "banned" in lines/<id>.json. Add your own words to GLOBAL."""
import json, re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
GLOBAL = {
    "\u2014": "em dash (RULES #8)", "\u2013": "en dash (RULES #8)",
    "elevate your": "AI tone", "unleash": "AI tone", "game-changer": "AI tone",
    "verified buyer": "invented testimonial (RULES #2)", "cinematic": "banned AI prompt word",
    "film grain": "banned AI prompt word", "8k": "banned AI prompt word",
    "guaranteed": "guarantee claim (RULES #4)", "cure": "medical claim (RULES #4)",
}
def main():
    if len(sys.argv) < 3: print(__doc__); sys.exit(2)
    line = sys.argv[1]; cfg = ROOT / "lines" / f"{line}.json"
    banned = dict(GLOBAL)
    if cfg.exists():
        for w in json.load(open(cfg)).get("banned", []): banned[w.lower()] = f"banned for line '{line}'"
    else: print(f"warning: no lines/{line}.json")
    bad = 0
    for f in sys.argv[2:]:
        for n, row in enumerate(open(f, encoding="utf-8"), 1):
            low = row.lower()
            for w, why in banned.items():
                if re.search(r"(?<![a-z0-9])" + re.escape(w.lower()) + r"(?![a-z0-9])", low) if w[0].isalnum() else w in low:
                    print(f"{f}:{n}: '{w}' -> {why}"); bad += 1
    print("PASS" if not bad else f"FAIL ({bad})"); sys.exit(1 if bad else 0)
if __name__ == "__main__": main()
