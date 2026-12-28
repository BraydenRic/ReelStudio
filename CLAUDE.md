# Notes for Claude sessions in this repo

This repo runs several social accounts. Read the docs for the part you're
touching **before** working on it. **Update them as you learn or the user
decides something**: other sessions and other PCs rely on them, and the
user asked for this to happen often (2026-12-06). Put dates on decisions.

| Part | Read first |
|---|---|
| **265-Reel Analytics Playbook & Viral Formula (Gate 1 Completion / Gate 2 Shares, Clean-Frame Lock, Tight Runtime, FB Audit)** | **`docs/analytics-viral-playbook.md`** |
| **High-Craft Blender Cinema & Viral VFX Breakdowns (2026 research, Blender 5.2 LTS/5.3 Cycles OptiX, 20M-city architecture, G4 Dual-EXR, 6-Gate Director Plan, Reusable Colab Studio)** | **`docs/blender-cinema/README.md`**, **`docs/blender-cinema/05-director-production-plan.md`**, **`colab/blender_cinema_studio.ipynb`** |
| **Shared Zero-Waste Colab GPU Offloader (`colab-offload`, L4/G4/A100, `--shards`, `--attach`, benchmarks & faults)** | **`docs/colab-offload.md`** |
| **Overnight V2 Perfection Recipes (Glass ASMR, Rainy Lofts, 2D Cartoon Storm, GPU Blender 60fps)** | **`docs/overnight-v2-recipes.md`** |
| **Locked Beat-Cut Timings (`main V2`, `Memory Reboot`, `Subwoofer Lullaby`, `Snowfall`)** | **`docs/dreamcore-beat-templates.json`**, **`docs/retrofuturism-recipe.md`** |
| **4-account rebrand + 2×/day handoff (2026-12-15 late night)** | **`REBRAND_HANDOFF.md`** |
| **What is in progress right now** | **`HANDOFF.md`** |
| Scripture accounts (retired 2026-12-15; IG accounts rebranded to `feralfootwork`, `offbeatzoo`, `pastthehill`) | `README.md`, `SPEC.md`, `REBRAND_HANDOFF.md` |
| Soft Spots (@softspots3, Facebook Page, TikTok @soft.spots5; **2×/day `12:00/19:00 PT`**) | `softspots/README.md`, `softspots/PLAYBOOK.md` |
| Google Flow (images free, video credits, 2K/1080p downloads) | `docs/google-flow.md` |
| The Endless Place (@the.endless.place, dreamcore; Facebook Page + TikTok; **2×/day `12:30/18:30 PT`**) | `endlessplace/PLAYBOOK.md`, `docs/dreamcore-account.md` |
| Posting for the video accounts (`facebook_page` + `instagram_login` modes) | `reelpost/README.md` |
| Adding more video accounts (rules, ideas) | `docs/growth-plan.md` |
| What makes satisfying/simulation Reels work (stay + send, real numbers, 88chimes concepts) | `docs/satisfying-research.md` |
| Style library (formats for the multi-theme account, reference research) | `docs/style-library.md` |
| never.places (@never.places, **rebranded 2026-12-15: Sunlit Liminal Waters Dreamcore**, **2×/day `11:00/17:00 PT`**) | `neverplaces/PLAYBOOK.md`, `REBRAND_HANDOFF.md` |
| Feral Footwork (@feral.footwork, **Animal Dancing #1 — street/hype**, ex-`bibleatnoon`, **2×/day `10:30/16:30 PT`**, IG-only) | `feralfootwork/PLAYBOOK.md`, `REBRAND_HANDOFF.md` |
| Offbeat Zoo (@offbeat.zoo, **Satisfying Macro ASMR** — pivoted 2026-12-18 from Animal Dance #2; leave `01–02` untouched & wait until ~Dec 30 to rename handle; **2×/day `13:00/19:30 PT`**, `03–10` queued Dec 19–22: 5 V5 Glass + Red-Hot Ice + Obsidian Pours + Crystal Keycaps, IG-only) | `offbeatzoo/PLAYBOOK.md`, `docs/overnight-v2-recipes.md` |
| past the hill (@past.the.hill, **Dreamcore #2 + Sunset Retrofuturism**, ex-`gitaatnoon`, **2×/day `11:30/17:30 PT`**, IG + TikTok via Buffer Free 3/3) | `pastthehill/PLAYBOOK.md`, `REBRAND_HANDOFF.md` |
| near.unreal (@near.unreal, **Dedicated Ultra-Futuristic Dreamcore account #9**, enabled 2026-12-17, **2×/day `10:00/16:00 PT`**, `01–10` queued Dec 18–22, `instagram_login` via `Bible at Noon Poster`) | `nearunreal/account.json` |
| unmade.frames (@unmade.frames, **Dedicated Zero-White Prismatic Retrofuturism account #10**, enabled 2026-12-17, **2×/day `13:30/19:30 PT`**, `01–10` queued Dec 18–22, `instagram_login` via `Bible at Noon Poster`) | `unmadeframes/account.json` |
| The Same Street (@the.same.street, uniform dreamcore; Facebook Page + TikTok; **2×/day `12:00/18:00 PT`, queued through Dec 24**) | `samestreet/PLAYBOOK.md`, `endlessplace/PLAYBOOK.md` → "Uniform dreamcore" |
| 88chimes (@88chimes, satisfying 3D & Elevated-2.5D made in Blender, multi-template; **3×/day `12:00/16:00/20:00 PT`, IG/FB queued through Dec 23 16:00 PT (`07–29`), TikTok via Buffer Free through Dec 19 noon (`07–16`)**) | `88chimes/PLAYBOOK.md`, `88chimes/lab/README.md`, `marble/README.md` |
| Planned "turn your phone sideways / wear headphones" account | `docs/growth-plan.md`; local branch `dreamy-style-wip` on the other PC (slowed Snowman + Aurora "Runaway") |

Standing rules from the user:
- **Write it down without being asked** (user, 2026-12-07, repeated): as
  soon as something works or gets approved, record the exact repeatable
  method (settings, prompts, timings, commands, file names) and every fault
  hit on the way, in the part's doc, and push. Same for anything that
  failed. The goal: once a thing is tuned, any session can repeat it.
- Don't guess UI click paths (Meta, TikTok, GitHub, Flow). Check the live
  page or official docs first, or ask for a screenshot.
- Never post or schedule anything unchecked. Verify images before use and
  regenerate weak ones. **HARD RULE (2026-12-16 post-mortem):** NEVER mass-generate
  untested overnight batches (burning credits across 4 accounts without showing
  samples first caused 67/76 Reels to be cut). Always:
  1. Read the proven account playbook (`samestreet/PLAYBOOK.md`, `endlessplace/PLAYBOOK.md`)
     BEFORE generating anything — for ALL 3 uniform dreamcore accounts (`@the.same.street`,
     `@never.places`, `@past.the.hill`), **ALWAYS use the exact locked `u-style.jpg` smooth
     miniature-3D style** (approved 2026-12-16: *"Yes, this is it! Amazing!"*):
     - Attach **`samestreet/brand/u-style.jpg`** via `Search assets: u-style` on EVERY prompt (`Nano Banana 3 · 9:16 · 2K · High · x2`).
     - Use the exact `week1` smooth miniature-3D header (*"Smooth and soft, very slightly stylised like a pristine 3D render or a miniature model… smooth round cartoon-soft white clouds"*) — NEVER photo-realistic wording, NEVER indoor tiled poolrooms!
     - Keep the **EXACT same style**, push **wildly creative mega-scale buildings/structures** (50-storey stacked-house skyscrapers, thousands of houses zoomed way back in concentric rings, floating square-lawn sky-cities with ladders, mile-tall step-pyramids of houses, slender pastel house-skyscrapers rising from turquoise water, sky-bridges of houses over clouds).
     - Always use **`endlessplace/sounds/main.m4a`** (`[3.622, 7.245, 10.879]`, `14.5s`).
  2. For animal dancing (`@feral.footwork`, `@offbeat.zoo`), follow the **exact verbatim 2-Step Hyper-Realistic TikTok 1:1 Swap Recipe in `feralfootwork/RECIPE.md` (locked & owner-approved 2026-12-16)**:
     - Source native `9:16` vertical everyday viral TikTok dances (clean framing, zero bystanders/text — e.g. `T02` Wassup, `T10` Like Jennie, `T11` Maps, `A02`, `A05` in `feralfootwork/PLAYBOOK.md`).
     - Strip audio (`-an`), upload H.264 `<= 15s` to Flow with **Settings → Return silent videos** ON, open `/edit/<id>` (**Direct Video Editor**, NOT Agent Chat):
       - **Step 1 (`3 cr/s`):** Swap humans → photorealistic upright animals on the **locked original background** (keeps exact limb/body choreo sync).
       - **Step 2 (`3 cr/s`, run on V2):** Keep the exact dancing animals & moves untouched and swap **ONLY** the background to an **extremely hyper-realistic, mundane raw handheld iPhone location** (ordinary suburban driveway / concrete parking lot / street / living room — **NEVER** AI-looking fantasy beaches, starry skies, or stylized clouds!).
     - Download `720p Original`, upscale to `1440×2560` via local GPU Real-ESRGAN, and mux the **exact original TikTok viral audio** back on at `1.00×` speed! (Note: Flow can slightly slow motion by a tiny fraction on dense cuts — visually QA every result before posting.)
  3. For **Retrofuturism × Prismatic Dreamcore** (locked & owner-approved 2026-12-16: *"literally perfect"*), follow the exact verbatim recipe in **`docs/retrofuturism-recipe.md`** (Google Flow project `5043d04b-78b9-40d4-aa8e-e68d9456a82c`):
     - Generate `2K` `9:16` keyframes directly inside Google Flow (`/image`, `Nano Banana 3 · 2K · High · x2 · 0 credits`) — **STRICTLY ZERO generic white walls/tiles** (replace white with coral-pink/lavender glazed tiles, blush-pink/turquoise terrazzo, rose-gold chrome, electric royal-cobalt mirror water, blazing rainbow prism beams, and soft airbrushed neon halation).
     - Animate stills for **`0 credits` (FREE on AI Ultra!)** using **`Veo 3.1 - Lite [Lower Priority]` (`4s`, `9:16`, verified `720×1280 @ 6.2 Mbps` in <45s!)**, upscale to `1440×2560` via local Real-ESRGAN, and assemble on **ONLY our 4 owner-approved, `0.5×`-verified millisecond-locked templates in `docs/dreamcore-beat-templates.json`**:
       - `main.m4a`: 4-scene (`[0, 108, 217, 326, 435]`) or **22-slot V2** (`[0, 14, 28, 41, 54, 108, 122, 136, 150, 163, 217, 231, 245, 259, 266, 273, 326, 340, 354, 368, 375, 381, 435]`, `start=0.012`, `end=14.512`, FIXED second half!). **HARD GUARD (2026-12-20):** NEVER use the retired Dec 11 `7.448 / 11.105` cuts — `samestreet/beats/04-template/beats.json` is permanently updated to `main_22slot_v2` and `samestreet/build_beats.py` blocks the old values automatically.
       - **`@88chimes` Zero-Bloat / Zero-Effects / Honest-Physics Standing Rule (2026-12-20, strengthened 2026-12-21 by owner):**
         1. **ZERO weird hit effects:** Strictly NO expanding wireframe shockwave torus hoops (`UnitWave`/`wave_objs`), NO glowing voronoi crack overlays, NO flying spark/particle clutter when balls hit a ring! Keep impacts 100% clean, grounded, and simple (like `double_honest_2d`).
         2. **ZERO text bloat:** No stacked multi-line HUDs, banners, or status labels (`RING 1/3`, `RING 2 BROKEN`, etc.). Keep it ultra-clean and simple (no text, or at most one whisper-minimal number/hook when strictly needed).
         3. **ZERO background music / pads / drones:** Pure clean, simple event-only hit sounds (`-7.5 dBFS` peak, matching `double_honest_2d/audio.py`).
         4. **Strict physical containment:** Balls MUST stay 100% inside the ring (`||ball_pos|| + ball_rad <= r_in` asserted every frame in `sim.py`; zero clipping or phasing outside the wall). NEVER render an unedited legacy `88chimes/lab/*_2d/scene.py` without first stripping `wave_objs`/shockwaves, sparks, and extra HUD text!
       - `35 · Memory Reboot` (`15.9s`, `16` shots, `0.995s` snare-locked — **owner call: ultra-vibrant pastel-neon futuristic / cyberpunk worlds!**).
       - `32 · Subwoofer Lullaby` (`16.2s`, `7` shots, `4.17s` intro + `2.00s` piano+sub chord-locked).
       - `26 · Snowfall` (`17.7s`, `6` shots, `start=9.391s`, drop at `2.53s` + `2.53s` chords + `5.07s` bridge + swell at `12.63s`).
       - *(Slow-glide / non-cut tracks: `33 · Resonance`, `34 · Space Song`, `20 · Lagoon`.)*
       Save paid Flow credits exclusively for `Omni 1.2 Flash` Direct Video Editing.
  4. For **Ultra-Futuristic Dreamcore (`@near.unreal`, owner-approved 2026-12-17)**:
     - Serene Year-2500 impossible megastructures (crystal sky-cathedrals, mirror-water monolith rings, orbital light ribbons, glass garden domes, desert solar arches, frozen moons — awe + calm, zero clutter, zero people, zero text, `Nano Banana 3` or `Nano Banana Pro` backup at `0 credits`, `9:16`).
     - Animate ALL slots for **`0 credits`** via **`Veo 3.1 - Lite [Lower Priority]` (`4s` for normal slots; `6s` ALSO `0 credits` for `26_snowfall` slot 4 and `32_subwoofer_lullaby` slot 1!)**, then assemble locally via GPU RIFE v4.26 (`24→30fps`) + Real-ESRGAN `realesr-general-x4v3` (`1440×2560`) across our 4 locked beat templates (`docs/dreamcore-beat-templates.json`).
     - **Flow `0-credit` backups & limits (2026-12-17):** When `Nano Banana 3` hits its daily free cap (~110 images), switch to **`Nano Banana Pro` (`0 credits`, fresh quota, identical quality)** or `Nano Banana 2.1`. After ~120+ free Veo animations in a single day, Flow may gate video animation with `"We noticed some unusual activity. Note that browser extensions that modify the page may cause issues"` — stop immediately and report to the owner rather than retrying/bypassing.
  5. Build 1–2 samples (images first for dreamcore) and get explicit user approval before scaling.
- The repo is public, and that's fine. Never commit `.env` or tokens.
- Clean up after any test (test downloads, test images in Flow, test posts) without being asked (2026-12-06).
  Copies put in Downloads for the user to watch are temporary: once a thing
  is posted or saved in the repo, delete them; never touch the user's own
  files there (cleanup done 2026-12-07).
- **Account isolation & Meta safety (2026-12-06, strengthened 2026-12-16 after false-positive hijack lock + Accounts Center split):**
  - Keep every Instagram account in its **own standalone Meta account** (own password + recovery contact): never add content accounts to the user's personal Accounts Center, never bundle multiple content accounts into one shared Accounts Center, and never create fake personal Facebook profiles.
  - **Don't scrape Instagram while logged in** (keep Instagram web research logged out in a separate clean profile, light/slow to avoid IP `429`s). Browser MCP is fine for Google Flow and TikTok Studio; automated posting uses official APIs (`reelpost` / `softspots`).
  - **NEVER bulk-delete posts or overnight-rebrand multiple established accounts in one sitting** (2026-12-15/16: wiping 172 Reels + renaming 3 handles + swapping 4 bios/avatars overnight triggered a false-positive Meta hijack/account-flipping lock across all 9 profiles; lifted ~30 min after ID verification).
- Other bots push to `main` (post records), so `git pull --rebase` before pushing.
- **Show only the best version** (user, 2026-12-08): if you can already see
  how a preview could be better, do it before showing it; don't present a
  version and offer the improvements as options. Take the time it needs.
- **Proven never.places templates** (exact recipe at the top of each): trip walker
  (`neverplaces/styles/trip-walker.md`), Runaway worlds (`neverplaces/styles/runaway-worlds.md`,
  2026-12-09), Snowman's journey (`neverplaces/styles/snowman-journey.md`), infinite zoom
  (`neverplaces/styles/infinite-zoom.md`), house tour (`neverplaces/styles/house-tour.md`,
  2026-12-10: one impossible house, still camera, "snowfall").
- **Generate each clip only as long as its slot needs** (user, 2026-12-09:
  "we shouldn't waste credits by generating too long of videos … all
  templates require different seconds"): read the slot length off the
  template's `cuts`, add the trim margin the clip needs (~0.3–0.5 s), and
  pick the shortest Flow length that covers it (3 s minimum; 2 s steps past
  10 s). Never a default length.
- **New template = stop after the images** (user, 2026-12-09: "for new
  templates and not repeat reels using a similar template we should stop
  after images and show me"): perfect the images, show them, and wait for
  the OK before spending video credits. Repeat Reels on a proven template
  go straight through to the preview.
- **Queue target (user, 2026-12-09): never.places and The Endless Place
  scheduled through the same last day as Soft Spots (Dec 22 now).**
- **Max quality is the default for every video account** (user, 2026-12-11:
  "if the tools are free and legit and make it better, make them the default
  so we get the maximum quality in every post"): download Flow clips as
  **720p Original size** (Flow's own 1080p upscale adds a wormy texture),
  then `architecture/build_tour.py` upscales them with **Real-ESRGAN to
  1440x2560** (best source; Instagram streams 1080p30 at most, measured 2026-12-12) and slows them with **RIFE v4.26**
  automatically when `~/rifeenv` exists (setup: `architecture/rife_slowmo.py`,
  `architecture/sr_upscale.py`; both models from their authors, sha256
  checked, MIT/BSD, free, local on the GPU). Stills (beat cuts) render at
  1440x2560 too. Details: `samestreet/PLAYBOOK.md` → "Best-quality pipeline".
- **Mandatory `$0` 3-Layer Video & Audio-Sync QA Gate (`scripts/qa_full.py`, 2026-12-18):**
  NEVER rely on built-in 1-FPS video reads (which miss 41ms morphs, sideways phase-overs, and AV desyncs) and NEVER spend paid Gemini API credits on QA. Before upscaling or approving ANY AI video clip, run:
  ```bash
  ~/rifeenv/bin/python scripts/qa_full.py clip1.mp4 [clip2.mp4 ...] --out /tmp/qa_out
  ```
  It runs 100% locally (`$0`) on CPU + RTX 4070 Ti SUPER in ~3s/clip across 3 layers:
  1. **Every-Frame Morph/Flicker Bursts (`video-qa` skill -> `anomalies_burst.png`)**: scans every frame at native FPS (`8×6` local morph + 2nd-order jerk) to catch 41ms disappearances/jumps/blurs.
  2. **Plumb-Line X-Ray + Silhouette Conservation + Audio-Pop & Sparse-Audio Detector (`scripts/qa_xray.py` -> `xray.jpg`)**: zoomed `4×4` contact sheet with plumb lines, synced audio waveform, Frame-0 cyan contour overlay onto the final settled frame, intro/tail pop alerts, and `SPARSE_AUDIO` (`active_audio_sec < 0.25s`, catches silent-cut / single-pop audio).
  3. **Local GPU Oxford `Synchformer` (`scripts/qa_synchformer.py`, isolated venv `/home/lm1/88lab/tools/syncenv`)**: AudioSet model (`24-01-04T16-39-21`) predicting AV offset (`±0.1s` precision) and `p(0.00s)`.
  Always visually inspect BOTH `anomalies_burst.png` AND `xray.jpg` before passing a clip.
  - **ASMR Audio Mastering Rule (2026-12-18 fault fix):** NEVER use single-pass dynamic `loudnorm=I=-15` on sparse ASMR clips — it pumps silent `-35..-50 dB` pre-cut ambience and Omni 1.2 Flash's `~5.5s` end-of-generation pops up by `+30 dB` (causing intro/tail audio blasts and making audio sound early/off-sync!). Always use **static linear gain** (`volume=+XdB` + gentle `alimiter`, zero dynamic pumping) and trim raw Omni 6s clips cleanly before any `5.5s` tail pop (`~5.2–5.3s` + soft fade-out).
  - **Zero Indoor Snow/Rain Leak Rule (2026-12-18 fault fix — `@softspots3` & cozy interiors):** `Veo 3.1 - Lite` smears falling-snow / falling-rain / blizzard wording (EVEN inside negative phrases like *"zero snow specks"*!) as a global screen-space overlay over dark indoor walls and floors. **NEVER** include ANY snow, rain, blizzard, winter-flurry, or particle tokens anywhere in a `Veo 3.1 - Lite` prompt for an indoor room! Put the snowy/rainy scenery in the `Nano Banana 3` still, animate ONLY localized interior warmth (firelight, candles, fairy lights, rising mug/bath steam, calm slow dolly push-in) using purely positive clean-interior wording, and ALWAYS verify with `scripts/qa_full.py --check-indoor-specks` (motion-invariant `9×9` true-speck detector, `<= 4.0/f`)!
- **A template = the same song + the same cut points** (user, 2026-12-09:
  "a template is almost always a type of video with the same audio … we don't
  want to have to line up the new audio every time"). A new Reel from a
  template reuses its `edit.json` song and `cuts` exactly and only drops new
  clips into the slots. **What changes is the content** (user, 2026-12-08):
  theme, characters, worlds, story, palette, hook, so every Reel still looks
  new next to the previous ones. A new song means a new template, only when
  the user asks for one.

## Setting up another PC (written 2026-12-06)

Git has all the code, docs, Reel folders (`softspots/scenes/`,
`endlessplace/reels/`) and sounds. What git does **not** carry:

1. **Secrets**: `softspots/.env` (Meta app keys, the Soft Spots Page token
   that never expires, TikTok keys). Copy it privately (USB stick, password
   manager), never through git or chat. GitHub Actions has its own copies as
   `SOFTSPOTS_*` secrets. Same for `endlessplace/.env` and `neverplaces/.env`
   (`FB_USER_TOKEN`, `FB_PAGE_ID`, `FB_PAGE_TOKEN`, `IG_USER_ID`; GitHub has
   `ENDLESSPLACE_*` / `NEVERPLACES_*`). Brand images live in the repo
   (e.g. `softspots/brand/`), not in Downloads. Only local commands need them; the
   page tokens never expire, and one `FB_USER_TOKEN` serves every account
   (`reelpost/README.md`).
2. **Tools** (needs `ffprobe` too: on the second PC it came from
   `conda create -p ~/ffenv -c conda-forge ffmpeg`, linked into `~/.local/bin`): Python 3.12, `pip install -r requirements-dev.txt` and
   `pip install -r softspots/requirements-dev.txt`, ffmpeg (plus libfribidi0
   for the scripture text), `gh` logged in (`gh auth login`) for workflow
   runs and secrets.
3. **Browser control for Claude**: install the Browser MCP Chrome extension
   and add the `browsermcp` MCP server to Claude Code (follow Browser MCP's
   own install instructions; don't guess them). Claude uses it for Google
   Flow, TikTok Studio scheduling, Instagram/Facebook settings and Gemini.
4. **Logins in that Chrome**: Google (Flow, Gemini), Instagram
   (the.endless.place, softspots3), Facebook (the Pages), TikTok
   (soft.spots5 / the.endless.place / never.places; the website holds one account at a time;
   TikTok Studio uploads also need Chrome's "local network access" allowed for
   tiktok.com once per PC, so it can fetch videos from localhost),
   GitHub.
5. **Claude's memory notes** (`~/.claude/...`) stay on each PC. These repo
   docs are the source of truth, so keep them updated.

Posting status (2026-12-08): Soft Spots posts by itself (GitHub Actions) and
TikTok is scheduled through Dec 22. **The Endless Place and never.places post
to Instagram/Facebook at noon Pacific every day** (user, 2026-12-08; were
15:00 and 17:00) through `reelpost` + `.github/workflows/reels.yml`, whose
scheduled runs wait for the post time (`reelpost/README.md`). TikTok keeps
the times already set in TikTok Studio (Endless 15:00 through Dec 16,
never.places 17:00). The Endless Place: Reels 01–10 posted or queued Dec
7–16 (next empty day Dec 17). never.places: Reels 01–02 up everywhere, 03
queued for Dec 9, 04 (trip walker, now a proven template:
`neverplaces/styles/trip-walker.md`) for Dec 10, all three platforms.

**Update (2026-12-10):** never.places **Reel 08 "Japan dream trip"** (trip
walker) scheduled Mon Dec 14 on all three; the dream flight was shelved
(`neverplaces/experiments/08-dream-flight/`). **The Endless Place Reels 11-12**
(new "POV dreams" style) scheduled Dec 17-18 and **Reels 13-16** ("I've been
here before" nostalgic places) Dec 19-22 on all three, so **The Endless Place
is done through Dec 22; never.places is also full through Dec 22** (09-16
on all three, rebuilt from 1080p clips on 2026-12-11; **since 2026-12-11 download
Flow clips as 720p Original size**, Real-ESRGAN does the upscale, see the
max-quality rule above). Chrome's TikTok **and Instagram** are logged in
as **the.same.street** now (2026-12-11) (how to switch: `endlessplace/PLAYBOOK.md` →
Status). Use the newest image model (Nano Banana 3) everywhere.

**Update (2026-12-15 late night):** Completed the full 4-account rebrand and 2×/day upgrade across the entire repo (full handoff in **`REBRAND_HANDOFF.md`**). Retired scripture posting (`accounts/{christianity,islam,hinduism}.json` disabled; `refresh-token.yml` stays active) and rebranded all 4 IG profiles live (handles, display names, 1080×1080 avatars, bios, and old grids wiped): **`@feral.footwork`** (`feralfootwork/`, Animal Dance #1, `10:30/16:30 PT`), **`@offbeat.zoo`** (`offbeatzoo/`, Animal Dance #2, `13:00/19:30 PT`), **`@never.places`** (`neverplaces/`, Dreamcore #1 — sunlit liminal waters, `11:00/17:00 PT`), and **`@past.the.hill`** (`pastthehill/`, Dreamcore #2 — sunlit skyward meadows, `11:30/17:30 PT`). Added native `instagram_login` support to `reelpost` so the 3 repurposed accounts post to Instagram using their existing auto-refreshing `IG_ACCESS_TOKEN_*` secrets, and upgraded `@the.endless.place` to 2×/day (`12:30/18:30 PT`, remaining Reels `10–16` run through Dec 19 12:30 PT). Every active account in the repo now posts at least 2×/day.

**Update (2026-12-16 — Meta false-positive hijack lock resolved; all 8 accounts back online):** Between `06:21` and `10:35 PT` after the overnight 4-account rebrand + 172-Reel bulk wipe, Meta's suspected-hijack system split all 9 profiles into separate standalone Meta accounts, locked `@feral.footwork` and `@past.the.hill` for suspicious activity, placed a 30-day linked messaging restriction on `@never.places` (spilled to the personal account via Accounts Center), and put a security checkpoint on Facebook. **Resolved (`~15:37 PT`):** All accounts unlocked (staying in separate standalone Meta accounts), Meta **lifted the `@never.places` restriction** ~30 min after ID verification, the `facebook.com` checkpoint was cleared, **all 8 posting tokens (5 never-expiring Facebook Page tokens + 3 `instagram_login` tokens) were refreshed, pushed to GitHub Secrets, and verified live (`8/8` green on `content_publishing_limit`)**, and both `.github/workflows/reels.yml` and `.github/workflows/softspots.yml` were **re-enabled**. Full details in **`HANDOFF.md`** and **`docs/growth-plan.md`**.

**Update (2026-12-17 — ALL 30 All-Animated `0-Credit` 1440p Reels Complete, QA'd & Queued across 4 Accounts):** Built, frame-cut verified (`100%` exact cut match), visually QA'd, and queued **30 brand-new `1440×2560 @ 30fps` all-animated Reels (172 unique worlds)** using **`0` Flow credits total** (`Nano Banana 3` / `Nano Banana Pro` + `Veo 3.1 - Lite [Lower Priority]` `4s`/`6s` + GPU RIFE v4.26 + Real-ESRGAN `realesr-general-x4v3`): **`@near.unreal`** (`nearunreal/reels/01–10`, Ultra-Futuristic Dreamcore, `10:00/16:00 PT`, Dec 18–22), **`@unmade.frames`** (`unmadeframes/reels/01–10`, Zero-White Prismatic Retrofuturism, `13:30/19:30 PT`, Dec 18–22), **`@never.places`** (`neverplaces/reels/18–22`, uniform `u-style.jpg` coastal megastructures, `11:00/17:00 PT`, Dec 20–22), and **`@past.the.hill`** (`pastthehill/reels/08–12`, uniform `u-style.jpg` skyward meadow megastructures, `11:30/17:30 PT`, Dec 19–21). Proven zero-error Flow Veo animation rule: always use pure native Browser MCP `click` + `type` (never synthetic `eval` `.click()`), 2 clips spaced `15s` apart, asserting `"Generating will use 0 credits"` on every clip (`50/50` Batch 3 clips succeeded with zero failures).

**Update (2026-12-21 — Shared Zero-Waste Google Colab GPU Offloader `/home/lm1/.local/bin/colab-offload` + 24/7 Vercel Schedules Auto-Post Dispatcher + Orca Mobile Relay):** Full Colab reference, live benchmarks, GPU rate table, and solved faults in **`docs/colab-offload.md`** (source `/home/lm1/tools/colab-offload/`, global skill `~/.agents/skills/colab-offload/SKILL.md`, shared with `/home/lm1/roblox-games`). Verified live on `fullstach@gmail.com` (`2,711.22 CCU` balance, `0.00/hr` idle): `T4` (`1.32 CCU/hr`), `L4` (`2.73 CCU/hr`, 22 GB Ada RT cores), `G4` (`12.35 CCU/hr`, 96 GB Blackwell RT cores via Web UI + `--attach auto`); Blender 4.5.5 Cycles OptiX verified pixel-identical (`1.88s/f` on `L4`), `Real-ESRGAN 1440p` (`0.44s/f`), `SeedVR2-3B` diffusion 1440p (`11.5s/f` on `L4` with `batch=9`/`tile=768`, superior filmic texture for hero Reels), Roblox `sm_89` CUDA wheels cached permanently in `/home/lm1/tools/colab-offload/wheels/sm_89/`, plus `--shards N` seamless multi-GPU PNG splitting and detached `setsid` watchdog + API `unassign` teardown. **Permanent Fallback Rule (owner, 2026-12-21):** ALWAYS keep all local pipelines (`~/rifeenv`, `bz3d`, Windows Blender 4.5, local scripts) intact as zero-CCU fallbacks. **24/7 PC-Off Scheduler Fix:** Because GitHub Actions `on: schedule` silently drops 85–90% of cron runs on public repos, deployed `$0/mo` **Vercel Schedules** project `/home/lm1/tools/reelstudio-scheduler/` (`lm1s-projects/reelstudio-scheduler`, managed with `/home/lm1/.nvm/versions/node/v22.23.2/bin/vercel` v69.7.0) invoking `workflow_dispatch` on `reels.yml` (`1,31 10-20 * * *` PT) and `softspots.yml` (`1,31 12,19 * * *` PT) using a repo-scoped fine-grained PAT (`GH_DISPATCH_TOKEN`), and split `.github/workflows/reels.yml` concurrency (`reels-test` vs `reels-post`) so pushes never cancel active posting runs. Also signed BGPC into Orca Cloud (`braystach@gmail.com`), paired Brayden's iPhone via E2EE **Orca Mobile Relay**, and switched Voice Bridge to the always-on `voice-bridge-router` daemon (`auto_post`).

**Update (2026-12-27 — Shot 01 V4 True Native 4K *Dune: Arrakeen* Cinema Cut + A24 Alternating-Wipe Breakdown Complete, QA'd & Documented):** Full repeatable pipeline, 2.35× Cycles OptiX turbo recipe (`155s/frame` native 4K on Colab `L4`, `~33.8 CCU` total for 240 frames + 7 layers, `0%` local GPU), zero-static 64-bit FFT theater-bass audio master, and honest V4 post-mortem / mandatory V5 perfection rules recorded in **`docs/blender-cinema/08-shot01-v4-postmortem-and-v5-standards.md`**. Key permanent rules for future Blender Cinema shots (Shot 02+): **(1)** NEVER scale a `TRELLIS.2` image-to-3D mesh into a kilometer-scale hero focal building (keep `TRELLIS.2` for mid/far city blocks & ships; build hero megastructures from CAD-crisp hard-surface geometry + true 8K Megascans PBR/displacement); **(2)** NEVER stretch low-density OpenVDB clouds >1 km across hero faces (use 6–8 compact high-density clusters + 3D fractal FBM erosion + `volume_bounces=4`); **(3)** Cycles GPU hierarchy is strictly **`G4` → `L4`** (NEVER `A100`/`H100` — zero RT cores — or `T4`), with 6-retry HTTP-429 SSH backoff hardened in `/home/lm1/tools/colab-offload/colab_offload_lib/core.py`; **(4)** Never use FFmpeg `alimiter`/`asoftclip` on loud scores (`max_dx` static) — use 64-bit zero-phase FFT EQ + `scipy` Gaussian lookahead leveling (`max_dx <= 0.08`, `0` clipped samples); **(5)** Owner decision (2026-12-27): post both Shot 01 V4 Blender Cinema Reels together on **`@88chimes`** (the dedicated Blender account; Trial Reels where eligible).

**Handoff (2026-12-09 evening, second PC done for the day):** never.places
is scheduled through **Sun Dec 13** on all three platforms: 04 trip walker
(Thu), 05 Snowman (Fri), 06 Runaway worlds (Sat, now a proven template), 07
long-distance otters on the Snowman template (Sun). **Next: Reel 08 for Mon
Dec 14** (use a proven template: same song + cuts, new content). The Endless
Place needs **Reel 11 for Dec 17** (Chrome's TikTok is on never.places; log
the.endless.place back in for its scheduling). Soft Spots runs out Dec 22
(needs a Christmas batch). On this PC the Ultra Google account is Chrome
**/u/1/**; `ffprobe` comes from `~/ffenv` (conda-forge) linked in
`~/.local/bin`. Chrome's Instagram web login here is the user's **personal**
account: don't use it for research. Status in `neverplaces/PLAYBOOK.md`.
