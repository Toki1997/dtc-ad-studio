#!/usr/bin/env bash
# Share your work: commit yours, pull the others' changes on top, then push. Works with no remote (commits only).
# Usage: bash tools/sync.sh "what changed"
cd "$(dirname "$0")/.."
msg="${1:-sync}"
if git grep -nI -E '^(<<<<<<< |>>>>>>> )' -- . ':!tools/sync.sh' >/dev/null 2>&1; then
  echo "STOP: conflict markers found. Fix these files first:"; git grep -lI -E '^(<<<<<<< |>>>>>>> )' -- . ':!tools/sync.sh'; exit 1
fi
git add -A
if ! git diff --cached --quiet; then git commit -q -m "$msg ($(git config user.name))"; fi
if ! git remote | grep -q .; then echo "Committed locally (no remote yet: git remote add origin <url>)."; exit 0; fi
if ! git pull --rebase -q 2>/dev/null; then
  git rebase --abort >/dev/null 2>&1
  echo "STOP: a teammate changed the same lines. Nothing pushed. Run: git pull --rebase, fix the files, git add -A, git rebase --continue, then sync again."; exit 1
fi
if git rev-parse '@{u}' >/dev/null 2>&1 && [ -z "$(git log '@{u}..HEAD' --oneline)" ]; then echo "Nothing new to push."; exit 0; fi
git push -q -u origin HEAD && echo "Pushed: $msg"
