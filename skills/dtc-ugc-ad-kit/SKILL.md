---
name: "dtc-ugc-ad-kit"
description: "Use when someone wants a finished short video ad (or a batch of hooks) for ANY product made end to end with AI: a reference video remade with the product, sunlit UGC inserts, 2-3 s hooks, optional voice-over, music, animated text and transitions, built by tools/adkit from one config. Works in any language."
---

# UGC ad kit (any product, end to end)

One job = one config `jobs/<JOB>.ad.json` + the generated files in `renders/<JOB>/`. `tools/adkit/build_ad.py` turns them into
finished 9:16 ads, one per hook. Working examples: `jobs/examples/DP-201.ad.json` (English, voice-over, 10 hooks) and
`jobs/examples/BB-001.ad.json` (Vietnamese, no voice-over, music + the clips' own sound, 1 hook).
Tool reference: `tools/adkit/README.md`. Prompts, models, costs: `tools/adkit/prompts.md`.

Load first: `RULES.md`, the line's `lines/<line>.json`, `bibles/<line>.md`, `learnings/lines/<line>.md`, `feedback/<line>/`, `hooks/hook_bank.json` (top hooks).

Needs: Higgsfield connector (images, video, voice, music), `ffmpeg` with `ffprobe`, `uv` (runs Pillow), and a Claude that can read images
(to check every still and contact sheet). Run `bash install.sh` once to check.

## Stage gates (build in stages, the maker reviews each)
| Stage | Output | Gate |
|---|---|---|
| 0 Setup | `python3 tools/adkit/new_job.py <JOB> <category> "<Product>" "<Mon D>" <Maker> --from jobs/examples/DP-201.ad.json` | none |
| 1 Product truth | what it is, how it looks on camera, what comes with it, price (or none) | none |
| 2 Reference split | parts A-D with a shot list | none |
| 3 Body | stills, clips, body parts A-D + full | maker reviews |
| 4 Hook 1 (+ VO) + music + text | first finished ad | maker reviews |
| 5 More hooks | H2 to H10 | maker reviews |
| 6 Deliver | export, spend row, job card, hook bank, sync | owner publishes |

## 1. Product truth (before any generation)
Look at the product page or photo. Write: 1. how it is used. 2. material and how it looks on camera (colours, shape, size only if known).
3. what comes with it. 4. price and offer, only if the maker gives one. 5. licensed art or logos: it must match the real product exactly.
Never invent sizes, prices or features. Upload the product photo to Higgsfield once and keep the media ids in `renders/<JOB>/media_ids.json`.

## 2. Reference body split
Cut the reference into 4-5 s parts: A open, B first use, C making or payoff detail, D finished. List every shot with time and action.
Find cuts with `ffmpeg -i ref.mp4 -vf "select='gt(scene,0.2)',showinfo" -f null -` and make a contact sheet (`qc.py sheet`).
If the reference has on-screen text, drop it and write new text for your product and market.

## 3. Body (stills, clips, frame check, body)
- One still per reference shot, plus 4-8 sunlit UGC inserts (same room, window side, faces out of frame).
- Use the reference frame only for composition ("copy the framing of image 2") and send the product photo as the main reference.
- Check every still before any clip: product identical to the photo, colours right, two hands, five fingers, right size. Regenerate only what fails.
  (BB-001: ingots came out as tiny beads in 5 stills. Fix: say "as big as a walnut, exactly like image 1, never tiny beads".)
- Clips: 2 s, or 3 s for open and finished shots. `happy_wan` at 720p. Check each with `python3 tools/adkit/qc.py sheet <clips>` and read the sheet.
  Trim to the stable part instead of regenerating (AI art often morphs after about 1 s).
- Fill `body.shots` with about 1 s per shot. Finished and review shots slower: speed 1.3, macro payoff 1.1.
- `uv run -q --with pillow python tools/adkit/build_ad.py jobs/<JOB>.ad.json --body-only` writes `out/<JOB>_body_A..D, full.mp4`.

## 4. Hook, voice, music, text
- Hook: 2-3 s, its own sound or spoken line, no voice-over in the hook. Headline: 2 lines, at most 40 characters.
- Voice-over (optional): desire first, offer, call to action. Generate with `seed_audio`. If it runs long, shorten the words, do not speed it up.
  No voice-over: set `"vo": {}`, `"clock": "body"` on text events, and `"body_audio": {"volume": 0.5}` so the clips' own sound (clinks, room tone) stays.
- Music fits the product world and market (BB-001: Tet instrumental with dan tranh and flute). `elevenlabs_music_v2_5`, `force_instrumental`.
- Text: one event per idea, kinds `glitch`, `slash`, `pop`, `price`, `cta`. Check the design fast with `--frames 1.5,4,8,20`.
- Fonts: the font must have your language's glyphs. Impact and Poppins lack Vietnamese diacritics, `brand/fonts/Kanit-Bold.ttf` has them.
- Build: `build_ad.py jobs/<JOB>.ad.json --hooks 1`, then `qc.py ad renders/<JOB>/out/<JOB>_H1.mp4` and read the sheet.

## 5. More hooks (same body, new 3 s hooks)
9 hooks, each a different angle and scene: call-out to the audience, pattern interrupt, pride ("I made this"), calm, display at home,
price shock, gift, a social scene. Make the 9 stills in one `generate_image_batch`, check them, then 9 clips in one `generate_video_batch`.
Add them to `hooks` and build with `--hooks all` (about 20 s per ad).

## 6. Check and deliver
- Every ad: `qc.py ad` (sheet + loudness: target -14 LUFS, peak at most -1 dBFS). Read the sheets. Say plainly what was measured but not heard.
- `--export` copies `<Mon D>_<Product>_<Maker>_Hook <n>.mp4` to `~/Downloads/<Mon D>_<Product>_<Maker>/`.
- Credits: one row per batch in `learnings/SPEND.md` (balance before and after).
- Review app: write `jobs/<JOB>.card.json` (format in `app/README.md`), then `bash tools/app_push.sh <JOB> <files>`. The person approves in the app.
- Hooks: add every hook to the bank (`tools/hook_bank.py add`). Feedback: `skills/dtc-feedback-loop`. Then `bash tools/sync.sh "<JOB>: ..."`.
- Lint + panel + reviewer before the owner sees it (`skills/dtc-panel-review`).

## Cost of a full job
DP-201: about 180 credits for 10 ads (22 stills + 19 clips 99, hook 1 + VO + music about 22, 9 hooks about 59). BB-001: about 79 for body + 1 hook.

## Mistakes already made (do not repeat)
- A reference frame leaked its own art into a still: use it only for composition and say so in the prompt.
- Tool colours wrong (green tray instead of white): name every colour from the product photo.
- Small printed text gets garbled: keep it small or out of focus.
- AI art morphs after about 1 s in moving shots: trim.
- Props too small (ingots like beads): give a real-world size ("as big as a walnut").
- Voice-over longer than the body: shorten the script.
- Price text over a shot that is not the product: time `price` inside the finished part.
- AI hook speech cannot be transcribed here: tell the maker to listen to every hook line.
- Missing glyphs (Vietnamese): check the font before building.
