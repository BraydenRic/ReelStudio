# past the hill playbook (@past.the.hill)

Rebranded **2026-12-15 night** from `gitaatnoon` (IG ID `17841415865939791`; old scripture posting disabled in `accounts/hinduism.json`, weekly token refresh still active via `refresh-token.yml`).

## Brand & Creative Lane (Dreamcore #2 — Sunlit Skyward Meadows & Solitary Horizons)
- **Handle:** `@past.the.hill` | **Display Name:** `past the hill`
- **Bio:** `somewhere past the last hill ☁️`
- **Avatar:** `pastthehill/brand/profile.jpg` (solitary pure-white spiral staircase rising off a lush sunlit green hill into sculpted cumulus clouds against a vivid blue sky)
- **Visual Blueprint (distinct cousin of `@the.same.street`, NOT a duplicate):**
  - `@the.same.street` owns **uniform suburban streets & identical rows of houses**.
  - `@never.places` owns **sunlit liminal waters, turquoise infinity pools & glass coastal horizons**.
  - **`@past.the.hill`** owns **open sunlit emerald hills, cliffside meadows, and solitary impossible landmarks reaching into towering summer clouds** — floating white staircases, lone doors on green ridges, endless cloud-bridges, isolated pastel observatories, giant wind-swept grass plateaus in razor-sharp HD daylight.
  - Follow the **max-quality pipeline** in `samestreet/PLAYBOOK.md` (720p Original downloads from Flow → Real-ESRGAN 1440×2560 upscale + RIFE v4.26 slow-mo, or native 1440×2560 beat-cut stills; open with a sendable/curiosity question hook like `"would you climb it?"` or `"pick one hill to stay on forever"`).

## Posting & Automation
- **Platforms:** Instagram only (user opted out of TikTok/Facebook for the 3 repurposed scripture accounts).
- **Schedule:** **2×/day** at **`11:30` and `17:30` America/Los_Angeles** (staggered from all other accounts).
- **Auth:** `instagram_login` (`graph.instagram.com/v26.0`, reusing `IG_USER_ID_HINDUISM` + `IG_ACCESS_TOKEN_HINDUISM`, refreshed every Monday by `.github/workflows/refresh-token.yml`).
- **How to queue a Reel:**
  1. Put `reel.mp4` (H.264, AAC 48 kHz, under 25 Mbps peak, 1440×2560) into `pastthehill/reels/NN/` (`01`, `02`, `03`, ...).
  2. Optional: `caption.txt`, `cover.jpg` (9:16 JPEG under 8 MB), `post.json` (`{"not_before": "2026-12-16T11:30"}`).
  3. Commit and push to `main` (required before posting so `video_url` is live on GitHub raw).
  4. Verify with `python3 -m reelpost pastthehill queue` and `python3 -m pytest -q reelpost`.
  5. Optional dry run: `gh workflow run reels.yml -f account=pastthehill -f mode=check`.

## Approved Style Formula (LOCKED 2026-12-16 — Owner: *"Yes, this is it! Amazing!"*)
- **EXACT SAME smooth miniature-3D uniform dreamcore style as `@the.same.street`, pushed to wildly creative mega-scale buildings/structures** (NEVER realistic photos, NEVER resort architecture, NEVER non-`main` songs).
- **Flow settings (`0 cr` images):** `Nano Banana 3 · 9:16 · 2K · High · x2`, **`samestreet/brand/u-style.jpg` attached via `Search assets: u-style` on EVERY prompt**.
- **Exact prompt header:** `Uncanny dreamcore landscape, vertical 9:16. Everything is too perfect, too clean and too uniform, like a place from a dream. Smooth and soft, very slightly stylised like a pristine 3D render or a miniature model, with a tiny bit of fine leaf texture in the trees and grass, sharp and clean, no grain, no haze, no people, no text. Lighting: every lawn one single bright green, a vivid deep blue sky with a few smooth round cartoon-soft white clouds, crisp even midday light, soft clean shadows, saturated colours. Scene: <creative mega-scale building/structure concept>. Use the reference image ONLY for its visual style (rendering, smoothness, texture, colour saturation). Do NOT copy its composition, its street or its time of day: follow the scene and the lighting described here, with a completely new camera position.`
- **Audio:** Always `endlessplace/sounds/main.m4a` (`[3.622, 7.245, 10.879]`, `14.5s` animated; exact 21 melody cuts for 22-image beat-cuts).
- **Approved reference concepts (`v3` & `v4`, 2026-12-16):** 50-storey skyscraper of stacked pastel houses with lawn balconies piercing a cloud ring; extreme-wide aerial of thousands of pastel houses in concentric rings around a turquoise pond; floating square-lawn house sky-city connected by white ladders; mile-tall step-pyramid covered in thousands of pastel houses; sky-bridge of pastel houses over clouds; grid of identical green domes each topped with a pastel house; colossal pastel tower on hill.

## Production Pipeline & Approved Queued Lineup (`02–06`, 2026-12-16 Evening — Owner Approved ALL 5!)
- **Flow project (`/u/5/`, see `HANDOFF.private.md`):** `Past The Hill` (`d3e762b0-b968-42c2-96d5-465c87e305fb`)
- **Approved Max-Quality Pipeline (`1440×2560 @ 30fps`, native real-time speed):**
  1. **Images (`0 cr`):** `Nano Banana 3 · 9:16 · 2K · High · x2` (`1530×2720`) with `samestreet/brand/u-style.jpg` attached via `Search assets: u-style` on EVERY prompt + exact `week1` miniature-3D header + wildly creative mega-scale pastel buildings/structures. Always show owner all stills before animating.
  2. **Video (`12 cr`/shot = `48 cr`/Reel):** `Omni 1.2 Flash · 9:16 · 720p · 4s · x1` (`3.92s` native duration → **`stretch x1.00`**, zero slow-mo morphing artifacts!). Visually QA every clip start/mid/end before assembling.
  3. **Assembly:** Local GPU `architecture/build_tour.py` (Real-ESRGAN `1440×2560` + `endlessplace/sounds/main.m4a`, `song_start: 0.012`, `cuts: [3.622, 7.245, 10.879]`, `song_end: 14.5`).
- **Posted (`01`, kept live per 2026-12-16 Meta anti-hijack rule) & Approved Queue (`02–06`, Dec 16–18 PT):**

| # | Slot (PT) | Format | Sound | Hook / Theme (`u-style.jpg` Creative Dreamcore) |
|---|---|---|---|---|
| 01 | Dec 16 11:30 | 4-shot Animated | Heavens (`13.6s`) | *(POSTED LIVE — kept up)* `would you climb it? ☁️` |
| 02 | Dec 16 17:30 | 4-shot 4s Native | `main.m4a` (`14.5s`) | **P1:** `which floor would you live on? 🏠☁️` (50-storey pastel house skyscrapers, floating sky-city & white ladders) |
| 03 | Dec 17 11:30 | 4-shot 4s Native | `main.m4a` (`14.5s`) | **P2:** `pick one hill to stay on forever 🌿🏠` (mile-tall pastel house step-pyramid, concentric hill rings, dome grid & spiral hill) |
| 04 | Dec 17 17:30 | 4-shot 4s Native | `main.m4a` (`14.5s`) | **P3:** `it's always 6:58pm here 🌅🏠` (pink-gold sunset pastel skyscraper, glowing hillside neighborhood, sunset sky-bridge & dome) |
| 05 | Dec 18 11:30 | 4-shot 4s Native | `main.m4a` (`14.5s`) | **P4:** `don't leave your house after midnight 🌙✨` (deep-indigo starry night glowing-window pastel house mega-structures) |
| 06 | Dec 18 17:30 | 4-shot 4s Native | `main.m4a` (`14.5s`) | **P5:** `which world would you wake up in? 🌸❄️` (snow-covered & cherry-blossom pastel house pyramids, sky-bridges & concentric hills) |
