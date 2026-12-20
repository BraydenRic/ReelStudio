# Feral Footwork playbook (@feral.footwork)

Rebranded **2026-12-15 night** from `bibleatnoon` (IG ID `17841458868136012`; old scripture posting disabled in `accounts/christianity.json`, weekly token refresh still active via `refresh-token.yml`).

## Brand & Creative Lane (Animal Dancing #1 — Street / Hype)
- **Handle:** `@feral.footwork` | **Display Name:** `Feral Footwork`
- **Bio:** `untrained. still on beat. 🐾`
- **Avatar:** `feralfootwork/brand/profile.jpg` (fluffy tuxedo cat in tiny oval sunglasses hitting a hip-hop freeze on a sunlit urban crosswalk)
- **Lane:** High-energy viral human street, hip-hop, gym, parking-lot, living-room, and club dance videos where the human dancer is replaced with an expressive hyper-real animal via Google Flow (cats, dogs, raccoons, bears, gorillas, huskies, foxes). Crisp, authentic real-world phone-cam / street lighting — NOT glossy CGI, NOT corny meme borders.
- **Distinct from `@offbeat.zoo`:** `@feral.footwork` owns **high-energy / street / hype** solo & crew choreography; `@offbeat.zoo` owns **deadpan / absurd / smooth exotic** animals. Never cross-post the same video across both accounts.
- **Captions:** Short, dry, witty one-liners (e.g. `untrained, still on beat 🐾`, `he did not have to go that hard 🐾`, `nobody taught him this`). Keep tags minimal or none.

## Posting & Automation
- **Platforms:** Instagram only (user opted out of TikTok/Facebook for the 3 repurposed scripture accounts).
- **Schedule:** **2×/day** at **`10:30` and `16:30` America/Los_Angeles** (staggered from all other accounts).
- **Auth:** `instagram_login` (`graph.instagram.com/v26.0`, reusing `IG_USER_ID_CHRISTIANITY` + `IG_ACCESS_TOKEN_CHRISTIANITY`, refreshed every Monday by `.github/workflows/refresh-token.yml`).
- **How to queue a Reel:**
  1. Put `reel.mp4` (H.264, AAC 48 kHz, under 25 Mbps peak, 9:16 1440×2560 or 1080×1920) into `feralfootwork/reels/NN/` (`01`, `02`, `03`, ...).
  2. Optional: `caption.txt` (overrides default caption), `cover.jpg` (9:16 JPEG under 8 MB), `post.json` (`{"not_before": "2026-12-16T10:30"}` to pin an exact slot).
  3. Commit and push to `main` (**required** before posting because `instagram_login` serves the video via GitHub raw URL).
  4. Verify with `python3 -m reelpost feralfootwork queue` and `python3 -m pytest -q reelpost`.
  5. Optional dry run: `gh workflow run reels.yml -f account=feralfootwork -f mode=check`.

## Production Pipeline & Lessons Learned (Updated 2026-12-16 Evening — Full Verbatim Recipe in `feralfootwork/RECIPE.md`)
- **Flow project (`/u/5/`, see `HANDOFF.private.md`):** `Animal Dance Lab` (`1e10e7ca-356a-408f-b847-f32e9c297f8e`)
- **PROVEN BREAKTHROUGH (2026-12-16 Evening) — True 1:1 Frame-for-Frame Viral Dance Character Swap inside Google Flow:**
  - **NEVER** slap recycled songs onto random stock dances or text-to-video animals (owner culled 17/19 overnight Reels on 2026-12-16 because off-beat non-viral dances flop!).
  - **HOW TO DO TRUE 1:1 VIRAL DANCE TRANSFER IN FLOW (2-Step Pipeline — Owner Approved 2026-12-16 on `T02` 3-Cat Wassup!):**
    1. Source clean native `9:16` vertical everyday viral TikTok dance clips (zero horizontal-to-vertical zoom-in, zero bystanders, zero text overlays; avoid celebrity close-ups or minors).
    2. Convert to **H.264 `yuv420p` 9:16 (`720×1280`), `<= 14.8s`, SILENT (`-an`)** and turn ON **Settings → Return silent videos** in Flow (bypasses `"Audio generation failed"` on copyrighted music and AV1 upload rejections).
    3. **Step 1 (Characters ONLY, `3 cr/s`):** Upload to Flow, open `/edit/<id>`, and prompt directly in **"Make a direct edit with Omni 1.2 Flash (up to 15s)"** (NOT Agent Chat!) to swap ONLY the human dancers into photorealistic upright animals (natural fur, no human clothes) while keeping the original background, lighting, cuts, and camera motion locked.
    4. **Step 2 (Hyper-Realistic Background ONLY, `3 cr/s`, on V2):** Keep the exact dancing animals & moves untouched and swap **ONLY** the background to an **extremely hyper-realistic, mundane raw handheld iPhone location** (weathered suburban driveway, ordinary asphalt parking lot, plain streetlights at night — **NEVER** AI-looking fantasy beaches, glowing clouds, or starry skies!).
    5. Download **720p Original**, upscale to `1440×2560` via local GPU Real-ESRGAN, and mux the **exact original TikTok viral audio** back on at **`1.00×` speed** — 100% split-second beat sync and 100% original visuals! *(Note: check Shot 2 for occasional slight Flow micro-slowdown; visually QA every clip before posting.)*
- **Status (`2026-12-16` Evening):** Account **PAUSED** (`"enabled": false`) with `01` posted live (kept up) and **`0` queued** (all old future Reels `02–03` cleared per owner instruction so we replace the entire queue with true 1:1 viral dance motion-transfer swaps!).

## Owner-Approved TikTok Viral Dance Reference Bank (2026-12-16)
Saved locally in `/home/lm1/88lab/approved_dance_refs/` (native `9:16` vertical, real TikTok audio, zero horizontal zoom-in):
- **`T02` — Wassup / Been a Minute (Native 9:16 Trio, `11.0s`, `930K` views):** `@cadelandmia/video/7712560342324235527` — owner favorite (*"T2 is really good!"*), clean outdoor trio, zero bystanders, zero text.
- **`T10` — Like Jennie (`20.0s`, `33.1M` views / `2.0M` likes):** `@karinaavx__/video/7484493936317205802` — clean outdoor solo dancer, zero text.
- **`T11` — Wait They Don't Love You / Maps (`7.9s`, `22.6M` views / `654K` likes):** `@shirin.d24/video/7434256850461265184` — clean night outdoor duo, zero text.
- **`A02` — Viral Night Beach Kittens + Viral Song (`7.8s`, `2.3M` views / `78K` likes):** `@its_pantherr/video/7670299563797892365` — owner noted this exact song is everywhere right now; recreate with our own animals/settings.
- **`A05` — Viral Chubby Closet Cats (`11.1s`, `300K` views / `32.5K` likes):** `@smithvrs/video/7713017303583018241` — trending right now; recreate with our own animals/settings.

## Queued Lineup (`01–20`, Dec 16–25 PT — 10 Full Days)
| # | Slot (PT) | Concept | Mode | Viral Audio |
|---|---|---|---|---|
| 01 | Dec 16 10:30 | 3 upright kittens in 2 AM wet strip-mall lot | Direct | MJ — *Wanna Be Startin' Somethin'* |
| 02 | Dec 16 16:30 | 2 upright kittens in 2 AM gas-station rain | Pexels duo transfer (15s) | Rihanna — *Lovin'* |
| 03 | Dec 17 10:30 | Fluffy tuxedo cat in sunlit NYC crosswalk | Direct | Diana Ross — *Upside Down* |
| 04 | Dec 17 16:30 | 3 chubby raccoons V-formation outside convenience store | Direct | Viral Swiss dance mix |
| 05 | Dec 18 10:30 | Siberian husky in late-night fluorescent gym | Direct | Jackson 5 — *ABC* |
| 06 | Dec 18 16:30 | Silverback gorilla pointing at camera in 2 AM parking garage | Direct | Shadowbox beat |
| 07 | Dec 19 10:30 | 2 golden retriever puppies synced in 2 AM kitchen flash | Direct | MJ — *Wanna Be Startin' Somethin'* |
| 08 | Dec 19 16:30 | Red fox street-shuffling on rain-wet neon sidewalk | Direct | Highway kittens beat |
| 09 | Dec 20 10:30 | Black bear full hip-hop footwork at 2 AM gas station | Pexels hip-hop transfer | Yuki Chiba — *Annyeonghaseyo* |
| 10 | Dec 20 16:30 | Calico cat smooth popping in 2 AM coin laundromat | Pexels groove transfer | Viral 25.2M dance track |
| 11 | Dec 21 10:30 | 2 fluffy corgis synced arms-up in parking garage | Pexels duo transfer (15s) | Silk Sonic Intro |
| 12 | Dec 21 16:30 | German Shepherd + orange tabby street cypher in neon alley | Direct | Red Bull Dance cypher beat |
| 13 | Dec 22 10:30 | Muscular red kangaroo boxing footwork on 2 AM subway | Direct | Shadowbox beat |
| 14 | Dec 22 16:30 | Chubby Shiba Inu upright footwork in 2 AM living room flash | Direct | Diana Ross — *Upside Down* |
| 15 | Dec 23 10:30 | Giant panda full street footwork at 2 AM convenience store | Pexels hip-hop transfer | Red Bull Dance cypher beat |
| 16 | Dec 23 16:30 | Siamese cat smooth choreography on neon bowling lane | Pexels groove transfer | Silk Sonic Intro |
| 17 | Dec 24 10:30 | Fluffy white Samoyed explosive footwork on 2 AM basketball court | Pexels hip-hop transfer | MJ — *Wanna Be Startin' Somethin'* |
| 18 | Dec 24 16:30 | 2 Doberman Pinschers synced footwork in wet underpass | Direct | Yuki Chiba — *Annyeonghaseyo* |
| 19 | Dec 25 10:30 | 3 tuxedo kittens V-formation under 2 AM gas station lights | Direct | Jackson 5 — *ABC* |
| 20 | Dec 25 16:30 | Brown grizzly cub + Siberian husky snow-day duet | Direct | Viral Swiss dance mix |
