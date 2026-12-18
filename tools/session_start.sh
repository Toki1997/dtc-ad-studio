#!/usr/bin/env bash
# SessionStart hook: pull, then tell Claude what is new since the last session.
cd "$(dirname "$0")/.."
echo "# Team sync"
if git remote | grep -q .; then git pull --rebase -q 2>/dev/null || echo "(pull failed: run bash tools/sync.sh)"; fi
last=$(git config --get studio.lastsession || echo "")
if [ -n "$last" ] && git cat-file -e "$last" 2>/dev/null; then range="$last..HEAD"; else range="-n 10"; fi
echo "## Changes since your last session"; git log $range --pretty='- %ad %an: %s' --date=short 2>/dev/null | head -15
echo "## Feedback waiting (status: proposed)"; grep -rl "^status: proposed" feedback 2>/dev/null | head -10
git config studio.lastsession "$(git rev-parse HEAD 2>/dev/null)" 2>/dev/null
true
