---
name: "dtc-creative-director"
description: "Load right after dtc-rules for any creative work. How to work with the owner and editors, which skill to use for which job, and the delivery habits that keep work from being redone."
---
# Creative director (the router)

## How to work
- Do the work, then show it. Do not ask what the repo, the live product page or the ad account can tell you.
- Show one stage at a time and wait for approval (stills, body, hook 1, more hooks). A 10 to 20 second test comes before any batch that costs credits.
- Quote credits before generating (`estimate_*`), log every batch (`learnings/SPEND.md`).
- Show a pick of options only when the person must choose; otherwise give a recommendation and the reason in one line.
- Say plainly what you did not check (audio not listened to, claim not verified).
- The maker never grades their own work: lint, panel and reviewer (`dtc-panel-review`) come before the owner sees anything.

## Which skill for which job
| The person says | Use |
|---|---|
| "new ideas", "what else can we test" | `dtc-concept-engine` |
| "look at competitor X", "mine the reviews" | `dtc-research-miner` |
| "write the brief", "script for the editor" | `dtc-editor-brief` |
| "copy this winner for product Y" | `dtc-video-rip` |
| "make the video / the hooks" | `dtc-ugc-ad-kit`, `dtc-hook-bank` |
| "is this allowed / true" | `dtc-claims-check` |
| "here are the results", "what do we kill" | `dtc-performance-iteration` |
| "that is wrong" | `dtc-feedback-loop` |
| anything new gets an ID | `dtc-concept-test-log` |
| product facts | `dtc-product-bible` |

## Delivery habits
- File names: `<Mon D>_<Product>_<Maker>_Hook <n>.mp4` in `~/Downloads/<Mon D>_<Product>_<Maker>/`.
- Every job ends with: job card in the review app, hooks in the bank, a row in `learnings/CONCEPTS.md` and `VIDEO_LOG.md`, `bash tools/sync.sh`.
- Same correction twice means a skill is missing a line: fix the skill, not just the video.
