---
name: "dtc-concept-engine"
description: "Use whenever someone asks for new ad ideas or concepts (any count). Turns research and winners into doors, distinct concepts and the right format. Every variant is a different buyer, moment and world."
---
# Concept engine

1. **Read first:** `bibles/<line>.md` (buyer, desire, objections), `learnings/PATTERNS.md`, `learnings/DOORS.md`, the top hooks (`python3 tools/hook_bank.py list --line <id> --top 10`), `vault/winners/`, newest `research/`.
2. **Find the carrier of each winner:** why it spends (the desire it hits, the proof it shows, the format). Write "This ad spends because ___" before porting anything.
3. **Doors:** a door is a way into the same desire from a new moment: a new buyer (gift giver, beginner, collector), a new situation (rainy day, after the kids sleep), a new proof (time lapse, price shock), a new objection answered ("I have no patience").
4. **Make concepts distinct:** for N concepts give each a different buyer, moment and world. If two share all three they are one concept.
5. **Pick the format** that carries the door: UGC hold-up, process time lapse, reaction, gift moment, before/after of the room, social scene. Prefer formats a reference winner already proves.
6. **Output per concept:** ID, door, one-line idea, reference ad, format, 3 hook angles, what could kill it, estimated credits.
7. **Gate:** the maker picks which to make. Then `dtc-concept-test-log`, `dtc-editor-brief`.
Never invent a door with no buyer words behind it: find the real sentence in reviews or comments (`dtc-research-miner`).
