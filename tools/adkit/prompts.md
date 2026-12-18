# Ad kit prompt templates (Higgsfield)

Fill the `{…}` parts from the product truth sheet (your product page and photos).
Always attach the PDP images as references: art/product image first, kit flat lay second, lifestyle third.
Never let a reference frame from the source video carry its own product or art (DP-201 s08 leaked the purple ACOTAR art).

## Models and cost (checked 2026-12-17)
| Job | Model | Settings | Cost |
|---|---|---|---|
| Still (shot frame, hook frame) | `nano_banana_3` | 9:16, medias role `image_references`, use_case `ugc` | 0.5 |
| Clip from a still | `happy_wan` | 720p, 9:16, 2 or 3 s, medias role `start_image` (a finished image job id works as the value) | 2 s = 4, 3 s = 6 |
| Voice over | `seed_audio` | voice Maeve `64cf4f1a-61c8-5938-9aea-83d12b2e1d13` (preset), wav 44.1 kHz, speech_rate 30 | about 1 |
| Music | `elevenlabs_music_v2_5` | duration about body length + 4 s, `force_instrumental: true` | about 1 |

Upload a local file: `media_upload` → `curl -X PUT -H "Content-Type: <type>" -H "If-None-Match: *" --data-binary @file '<url>'` → `media_confirm`.
Wait with `jobs_wait` (15 s per call). Results are cloudfront URLs: download with curl into `renders/<JOB>/…`.
Keep a note of credits spent per batch (the team we built this for capped a job at 400 credits).

## 1. Body shot still (remake one reference shot with our product)
```
Vertical 9:16 realistic phone photo, top down / 45 degree view (copy the framing of image 1).
{ACTION from the reference shot, e.g. two hands unroll a paper roll on a desk}, revealing {HERO PRODUCT}
(exactly like image 2: same art, same colours, same layout). {MATERIAL as it looks on camera}.
Background: {surface and room that suit the product}, warm window sunlight from the left.
Real skin, two hands, five fingers each, no extra objects, no readable text except what is printed on the product.
```
References: reference frame (composition only), PDP art, PDP kit flat lay.

## 2. Sunlit UGC insert (sunlight on purpose, it reads as real UGC)
```
Vertical 9:16 realistic phone photo in a cosy room, bright sunlight through a window on the {left} side,
soft sun patches on the {desk}. {ONE simple action with the product}: {e.g. a hand tilts the tray so the diamonds sparkle}.
Same room, same window side, same hands as the other shots, face out of frame.
{PRODUCT TRUTH: colour of tools, shape, size}. Real skin, five fingers, no text.
```

## 3. Clip from a still (body)
```
Real handheld phone clip. {The same action continues slowly and naturally: …}. Steady camera with a tiny drift,
the {art / product} stays exactly the same and does not change or morph. Natural sound of {the action}, no music, no voice.
```
2 s for most shots, 3 s for the open and the finished shots (more room to trim).

## 4. Hook still (person + product, 9:16)
```
Vertical 9:16 selfie style UGC photo: {who: age, hair, outfit} in {sunlit place that fits the hook}, {pose with the product},
{the finished product exactly like image 1}. {Expression that fits the line}. Real skin, natural hands, five fingers each, no text.
```
Scene ideas that worked on DP-201: fan meeting (two fans spot the product on a counter), desk hold-up, pointing at the camera in a kitchen,
relaxed at the desk mid project, gesture at the framed piece on the wall, tilt so it catches the sun, hug to the chest.

## 5. Hook clip with its own line (no VO in the hook)
```
Real phone selfie clip in warm window sunlight. {Small action}, she looks into the camera and says clearly: "{LINE}"
Natural lip sync, steady hands, the {product} stays identical. Only her voice, no music.
```
Line: 6 to 8 words so it fits 3 s. Check with `qc.py speech` that it ends before 2.9 s, then listen.

## 6. Voice over (body only)
Write the script in English, 45 to 55 words for a 20 s body. Desire first (own it, make it, calm, the payoff), then the offer
from the live PDP, then "Get yours today." Write numbers as words for the voice ("twenty six ninety nine").
Read it aloud once: short sentences, no claims you cannot back up.

## 7. Music
```
{World of the product} inspired instrumental, {mood}, steady rhythm for fast cuts, no vocals, not loud, {length} seconds.
```
DP-201 (anime): "anime inspired, dark and stylish, Japanese instruments, driving but not loud".
