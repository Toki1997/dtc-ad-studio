---
name: "dtc-performance-iteration"
description: "Use when reading ad results, deciding kill / fix / iterate, running the weekly creative review, iterating a winner, or writing primary text and headlines."
---
# Performance and iteration

## 1. Read the numbers
Per creative: spend, purchases, CPA vs the line's cap (`lines/<id>.json`), hook rate (3 s views / impressions), hold, CTR, thumb-stop. Wait for enough spend (about 2 to 3 times the CPA cap) before a verdict. Record on the hook rows: `python3 tools/hook_bank.py result <id> ...`.

## 2. Verdict
| Situation | Verdict |
|---|---|
| CPA under cap with spend | Winner: iterate |
| Good hook rate, weak CTR or purchases | Fix the body or offer |
| Weak hook rate, good everything after | Fix the hook only |
| Over cap after enough spend | Kill, log why |

## 3. What fatigue looks like
CTR falling → swap visual, keep copy. Hook rate falling → new hooks, same body. Everything falling → new door or new format, same idea.

## 4. Iterate a winner
- Write "This ad spends because ___" first. Never rebuild from memory, get the real file.
- Iteration = one change, same buyer. Variation = new buyer. Do not mix them in one test.
- Order of levers: hooks, then format, then objection, then voice, then sub-avatar.
- Suggested 10 per winner before new concepts: 5 same look + new hook, 3 same look + new door, 2 same hook + new format.

## 5. Primary text and headlines
Structure that works for most DTC: a moment from their life, absolve them, how it works once, proof, timeline, offer, close. Headline 5 to 10 words, specific (a number or a fact), desire or curiosity led. Lint and claims-check before launch.

## 6. Results log and weekly review
Row per creative: ID, product, door, format, hypothesis (written before launch), spend, hook rate, hold, CTR, CPA, verdict, why → `learnings/CONCEPTS.md` and `learnings/PATTERNS.md`. No hypothesis, no launch; log failures.
Weekly: every creative against the cap, top 5 spenders, new objections from comments. Output a list: concept · owner · type of iteration · hypothesis · due date.
