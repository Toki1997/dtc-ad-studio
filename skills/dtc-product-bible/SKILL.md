---
name: "dtc-product-bible"
description: "Use for any product line: facts, buyers, winners, dead doors. Builds lines/<id>.json and bibles/<id>.md from the live product page."
---
# Product bible

New line: open the live product page (the built-in browser; `<store>/products/<handle>.json` has exact data on Shopify), then fill
`lines/<id>.json` and `bibles/<id>.md` from `_TEMPLATE`. Rules:
- Word for word from the page. Never invent sizes, materials, prices or contents.
- Date every price. Write today's price, compare price and percent off.
- Note what is NOT on the page (no box, no frame included, size unknown) so ads do not show it.
- Save product images to `assets/<id>/<hero>/` and upload them to Higgsfield once; keep the media ids in `renders/<JOB>/media_ids.json`.
- Doors (angles) go to `learnings/DOORS.md`; winners to `vault/winners/`.
Re-read the page before every brief: the offer changes.
