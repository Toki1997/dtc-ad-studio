---
name: "dtc-concept-test-log"
description: "Use at every stage of any ad concept: before writing (check and log as idea), when writing starts, when copy and visuals are done, at launch, and when reading results. Gives each concept an ID, a status and a verdict."
---
# Concept test log (`learnings/CONCEPTS.md`)

One row per concept. Nothing launches without a row and a hypothesis written BEFORE launch.

## Columns
Concept ID · Line · Product · Reference (winner or competitor ad it ports) · Door (the angle into the buyer's desire) · Hooks (ids from the bank) · Status · Lessons.

## IDs
`<line initials>-<maker number><nn>`, e.g. `DP-201`. Each maker keeps their own block of numbers (editor 1 = 1xx, editor 2 = 2xx) so work never collides.

## Statuses
idea → checked (not a repeat of a dead concept) → writing → in production → launched → read (day 3 to 4) → winner / iterate / killed.

## The checks
1. Before logging an idea: search the table and `learnings/DOORS.md` for the same door on the same line. If it died, say why this time is different.
2. Before launch: hypothesis in one sentence ("This works because ___, for ___"), primary metric, kill line (the CPA cap in `lines/<id>.json`).
3. At the read: numbers on each hook row (`tools/hook_bank.py result`), verdict (`dtc-performance-iteration`), and one lesson in the Lessons column.
Failures are logged too: a dead concept saves the next person's credits.
