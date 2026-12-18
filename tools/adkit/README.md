# Ad kit: build a finished UGC ad for any product from one config

How to run the whole job: `skills/dtc-ugc-ad-kit/SKILL.md`. This file is the reference for the tools.

| File | What it does |
|---|---|
| `new_job.py` | Makes `renders/<JOB>/{ref,stills,clips,final,hooks,out}` and `jobs/<JOB>.ad.json` (from `template.ad.json` or `--from` a finished job) |
| `build_ad.py` | Builds every hook as a finished 9:16 ad: hook clip with its own sound, body shots with smooth transitions and per shot speed, VO, ducked music, whooshes and clicks, animated text, -14 LUFS. Also `--body-only`, `--frames`, `--export` |
| `qc.py` | Contact sheets, loudness, where speech ends |
| `prompts.md` | Higgsfield models, costs and prompt templates for stills, clips, hooks, VO, music |
| `template.ad.json` | Empty config, white words with a red highlight |
| `../../jobs/examples/` | Two working examples: DP-201 (diamond painting, English, VO, 10 hooks) and BB-001 (banana bowl, Vietnamese, no VO, 1 hook) |

Run (PIL is not in system Python):
```bash
uv run -q --with pillow python tools/adkit/build_ad.py jobs/<JOB>.ad.json --hooks all --export
```
About 20 s per ad on a recent Mac.

## Config fields
All file paths are relative to `workdir` (default `renders/<JOB>`). Fonts may be absolute or relative to the repo.

| Field | Meaning |
|---|---|
| `job`, `product`, `line` | Job id, product name, product line id |
| `out_dir`, `export_dir`, `export_name` | Output folder in workdir; `--export` copies to `<export_dir>/<export_name>_Hook <n>.mp4` |
| `size`, `fps`, `loudness` | 720x1280, 30, -14 |
| `theme` | `font`, `main` (word colour), `accent` (highlighted words in `[ ]`), `glow`, `stroke`, `badge`, `button_from`/`button_to` (CTA gradient). RGB lists. Optional `font_index` (face inside a .ttc) and `line_height` (default 1.08). Vietnamese text: Impact and Poppins lack the diacritics, use `/System/Library/Fonts/HelveticaNeue.ttc` index 9 (Condensed Black) |
| `body_audio` | `{"volume": 0.5}` mixes each body clip's own sound (clinks, room tone) under the music. Use it for ads with no VO |
| `body.shots` | `[part, clip, start, length, speed]`: clip = `<clips_dir>/<clip>.mp4`; `speed` 1.3 = 30% slower (output length = length x speed). Parts are letters A, B, C, D… |
| `body.first_transition` | Hook to body (default `wipeleft` 0.15 s) |
| `body.part_transitions` | Into each part, e.g. `{"B": ["fadewhite", 0.22]}` |
| `body.inner_transitions` | Cycled between shots of the same part (ffmpeg xfade names) |
| `vo` | `file`, `offset` (s after the body starts), `tail` (s after VO ends), `volume`, `script` |
| `music` | `file`, `volume` (0.55 then ducked under the VO), `duck` |
| `sfx` | `whoosh` (at every part start), `click` (on every text entrance), volumes |
| `hook_text` | Style of the hook headline: `kind` (`glitch`/`pop`/`slash`), `y`, `size` |
| `text` | Body text events. `t0`/`t1` in seconds of the VO (`"clock": "body"` to count from the body start). `t1` missing = to the end |
| `hooks` | `n`, `file`, `dur` (2-3 s), `text` (headline, `|` new line, `[ ]` highlight), `line` (what is said) |

### Text event kinds
| kind | Effect | Fields |
|---|---|---|
| `glitch` | Words pop in with an RGB split and a small glitch flicker | `text`, `y`, `size` |
| `pop` | Words bounce in one by one with sparkles | `text`, `y`, `size`, `line_delays` (e.g. `[0, 1.7]`: line 2 lands when the VO says it) |
| `slash` | A light slash sweeps across, words snap in behind it | `text`, `y`, `size` |
| `price` | Old price crossed out, new price bounces in, tilted badge | `old`, `new`, `badge`, `y` |
| `cta` | Gradient button with an arrow, shine and pulse; URL under it; legal line at the bottom | `label`, `url`, `legal`, `y` |

Every event exits with a quick scale and fade. Text sits at y 930 (lower third), the hook at y 120 (top), price and CTA around 1010-1135.
Keep text out of the bottom 150 px for Meta's UI, and headlines at most 40 characters (no em dash, no hyphens).
