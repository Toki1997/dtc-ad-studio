# Setup (once per machine)

1. **Claude Code** (CLI or the Claude desktop app, Code tab), signed in.
2. **Tools:** `ffmpeg` 6.0+ with `ffprobe`, `uv`, `python3`, `git`. macOS: `brew install ffmpeg uv git`.
3. **Higgsfield connector** in Claude (Settings, Connectors). It makes images, clips, voice and music; credits come from your own Higgsfield account.
4. **Clone and check:**
   ```bash
   git clone <your repo url> dtc-ad-studio && cd dtc-ad-studio && bash tools/doctor.sh
   ```
5. **Your brand:** fill `BRAND.md` (name, store URL, voice, offer rules, banned words, market and language).
6. **Your first product line:** copy `lines/_TEMPLATE.json` to `lines/<id>.json` and `bibles/_TEMPLATE.md` to `bibles/<id>.md`, fill them from the live product page.
   Or just ask Claude: "add a product line for <product page URL>".
7. **Git name:** `git config user.name "Your name"` (it goes on every feedback entry and ad name).
8. Open Claude Code in this folder and say hello. It reads `CLAUDE.md` and asks who you are.

## Team
Create a private GitHub repo, `git remote add origin <url>`, `git push -u origin main`, invite teammates. Everyone runs `bash tools/sync.sh`
at the end of a session (the SessionEnd hook does it for you). See `TEAM.md` for who may write rules.
