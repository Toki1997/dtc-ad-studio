---
name: "dtc-research-miner"
description: "Use for research: finding scaling competitor ads, tearing down a winner, mining reviews and comments into buyer words and doors."
---
# Research miner

## Find ads worth copying
Competitor ads running 60+ days, or several copies of the same ad. Use the platform ad library, the competitor's page and creative-report exports. Save each to `vault/competitors/<line>/<brand>_<slug>.md` (link, run length, copies, format, hook, what it shows) and download the video to `renders/` (not git).

## Tear a winner down
For our own or a competitor winner, index the video (`eyes` skill if available: transcript, on-screen text, cuts, sound), then write `breakdowns/<line>_<slug>.md`:
hook (words, shot, seconds), body parts with times (A open, B first use, C making/payoff, D finished), every cut and speed, text style, music, voice, offer, CTA, and **why it spends** in one sentence. This is the input for `dtc-video-rip`.

## Mine reviews and comments
Sources: your own reviews (1-star and 5-star), competitor reviews, ad comments, Reddit and forum threads, support emails.
Write `research/<line>_<source>_<date>.md`:
- Buyer words: the exact sentences, with count and source link.
- Desires and fears, ranked by how often.
- Objections, and the honest answer for each.
- Situations and gift stories (who for, when).
- New doors, each backed by a quoted sentence → `learnings/DOORS.md`.

## Rules
Quote, do not paraphrase. Numbers need a source and a date. Personal data of customers never goes in the repo.
