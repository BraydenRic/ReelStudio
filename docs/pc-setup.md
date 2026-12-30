# Setting Up Another PC

Git holds all code, playbooks, docs, Reel folders (`softspots/scenes/`, `endlessplace/reels/`, etc.), and sounds. What Git does **not** carry:

1. **Secrets (never commit or paste in chat):**
   - Copy local `.env` files privately (password manager / USB) for any account run locally: `softspots/.env`, `endlessplace/.env`, `neverplaces/.env`, `samestreet/.env`, `88chimes/.env`, and `instagram_login` account `.env` files (`feralfootwork/`, `offbeatzoo/`, `pastthehill/`, `nearunreal/`, `unmadeframes/`).
   - GitHub Actions holds its own copies as repository secrets (`SOFTSPOTS_*`, `ENDLESSPLACE_*`, `NEVERPLACES_*`, `SAMESTREET_*`, `CHIMES88_*`, `IG_ACCESS_TOKEN_*`, etc.).
   - Brand images live in the repo (e.g., `softspots/brand/`, `samestreet/brand/u-style.jpg`), not in Downloads.
   - Facebook Page tokens never expire; one `FB_USER_TOKEN` serves all Facebook-Page accounts (`reelpost/README.md`).

2. **CLI & Local Media Tools:**
   - Python 3.12 + `pip install -r requirements-dev.txt` + `pip install -r softspots/requirements-dev.txt`.
   - System `ffmpeg` and `ffprobe` (`sudo apt install ffmpeg`, plus `libfribidi0` if rendering RTL text).
   - `gh` authenticated (`gh auth login`) for workflow runs and GitHub Secrets.
   - Local GPU upscaling/interpolation (`~/rifeenv`, Real-ESRGAN + RIFE v4.26): see `architecture/rife_slowmo.py` and `architecture/sr_upscale.py`.
   - Local Synchformer AV-sync venv (`/home/lm1/88lab/tools/syncenv`): see `scripts/qa_synchformer.py`.
   - Remote GPU offloading (`colab-offload` CLI): see `docs/colab-offload.md`.

3. **Browser Control (`browsermcp`):**
   - Install the Browser MCP Chrome extension and wire the `browsermcp` MCP server so agents can operate Google Flow and TikTok Studio inside Chrome.
   - Keep Chrome logins clean: Google (Flow / AI Ultra), TikTok Studio (allow Chrome's "local network access" for `tiktok.com` once per PC if serving previews from localhost), and GitHub.
   - Never scrape Instagram while signed into a personal or content account; use a logged-out profile for web research.

4. **Shared Docs & Memory:**
   - Keep `HANDOFF.md`, account `PLAYBOOK.md` files, and `docs/` updated whenever a repeatable recipe, handle, or failure mode changes — other PCs and sessions depend on them.
