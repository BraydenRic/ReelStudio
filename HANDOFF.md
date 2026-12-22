# Handoff: what is in progress (updated 2026-12-21 evening Pacific)

> **⚡ 2026-12-21 UPDATE — 24/7 VERCEL SCHEDULER LIVE, `@88chimes #37` QUEUED, COLAB GPU OFFLOADER LIVE, 7/9 CHANNELS THROUGH MON DEC 28:**
> - **24/7 PC-Off Cloud Auto-Post Dispatcher LIVE (`lm1s-projects/reelstudio-scheduler`):** Replaced unreliable GitHub Actions `on: schedule` (which dropped 85–90% of runs for 3–10h gaps) with `$0/mo` **Vercel Schedules** (`/home/lm1/tools/reelstudio-scheduler/`, deployed at `https://reelstudio-scheduler.vercel.app`, using `/home/lm1/.nvm/versions/node/v22.23.2/bin/vercel` CLI `69.7.0`). Runs `dispatch-reels` (`1,31 10-20 * * *`, `America/Los_Angeles`, `jitter: 15`) and `dispatch-softspots` (`1,31 12,19 * * *`) via fine-grained PAT (`GH_DISPATCH_TOKEN`, `BraydenRic/ReelStudio` `Actions: write` only) calling GitHub `workflow_dispatch` (skipping if an active run is already in progress). Also separated `.github/workflows/reels.yml` concurrency (`reels-test` vs `reels-post`) so code pushes never cancel a live posting run, and caught up all 8 overdue accounts cleanly (`50946083352`).
> - **Queue Scoreboard (7/9 active channels done through Mon Dec 28):** `@the.endless.place` (`#35`), `@the.same.street` (`#35`), `@offbeat.zoo` (`#21`), `@softspots3` (`#37`), `@never.places` (`#35`), `@near.unreal` (`#22`), and `@88chimes` (`#37`, `CHIMES_GROW_CLEAN_2D_60FPS_1080P.mp4` approved & queued for Mon Dec 28 20:00 PT; 2×/day `12:00/20:00 PT`). Only **`@unmade.frames` (`#19–22`)** and **`@past.the.hill` (`#23–26`, pink-vs-green A/B test live Dec 21–22)** remain to reach Mon Dec 28.
> - **Next `@88chimes` Zero-Bloat Concepts (`#38–40`):** `polygon_morph_2d` (`obsidian_gold`), `twin_gravflip_2d` (`midnight_jewel`), and `mosaic_pack_2d` (`travertine_studio`) simulated & hero stills rendered on Colab `L4` for owner review before full 60fps Cycles renders.
> - **Google Flow Cooldown:** `fullstach@gmail.com` hit *"We noticed some unusual activity"* at `~1:11 PM PT` Dec 21 after a long 0-credit Veo streak — keep paused until cooled off; pace future waves to `15–25` clips with `35–60s` spacing.
> - **Shared Zero-Waste Colab GPU Offloader LIVE (`docs/colab-offload.md`):** `/home/lm1/.local/bin/colab-offload` (shared with `/home/lm1/roblox-games`, global skill `~/.agents/skills/colab-offload/SKILL.md`, `2,711.22 CCU` balance, `0.00/hr` idle). Verified live on `L4` (`2.73 CCU/hr`): Blender 4.5.5 Cycles OptiX pixel-identical (`1.88s/f`), `Real-ESRGAN 1440p` (`0.44s/f`), `SeedVR2-3B` diffusion 1440p (`11.5s/f` with `batch=9`/`tile=768`), Roblox `sm_89` CUDA wheels prebuilt & cached, plus `--shards N` seamless multi-GPU PNG splitting, `--attach auto` (for Chrome-allocated `G4` `12.35/hr` / `A100` / `H100`), detached `setsid` watchdog + API `unassign` teardown, and **permanent local-fallback rule** (never remove local GPU pipelines).
> - **Orca Mobile Remote Access + Always-On Voice Router LIVE:** BGPC signed into `braystach@gmail.com` and Brayden's iPhone paired via E2EE **Orca Mobile Relay** (works off home Wi-Fi / cellular). Voice Bridge upgraded to always-on `voice-bridge-router` daemon bound to `auto_post` (`Reel Studio`).

> **🔥 2026-12-18 OVERNIGHT V2 PERFECTION RUN COMPLETE — 22 QA-VERIFIED REELS STAGED LIVE ON `http://localhost:8780` (ZERO UNAPPROVED LIVE POSTING!):**
> - **Total Flow Credits Spent:** Only **`18 cr`** (one `Omni 1.2 Flash` A/B test; free `Veo 3.1 - Lite [Lower Priority]` with `Return silent videos = false` beat paid Omni cleanly on locked macro glass-cutting!). Remaining Flow balance: `~20,016` credits.
> - **All 22 Overnight V2 Reels** were visually 8-frame QA-verified (weak takes rejected & regenerated!) and staged at the top of `http://localhost:8780` for owner Pick/Skip review before any scheduling (full repeatable recipes & fixes in **`docs/overnight-v2-recipes.md`**):
>   1. **Pillar 1 — 5× Perfected Macro Glass Cutting ASMR (`18s · 1440×2560 @ 30fps · 0 cr · native 48kHz crunch audio`):** 15/15 intact-to-sliced horizontal crystal cuts (`V2_GLASS_01–05`: Sushi/Kiwi/Tuna, Dragonfruit/Mango/Watermelon, Volcanic Molten Obsidian/Matcha Cake/Honeycomb, Croissant/Butter/Cinnamon Swirl, Rainbow-Opal Prism/Sakura Swiss Roll/Pomegranate Terrine).
>   2. **Pillar 2 — 5× Inside-the-Room Rainy Cozy Sanctuaries (`8s · 1440×2560 @ 30fps · 0 cr · native rain/thunder/hearth audio`):** Zero floating exterior borders (`V2_LOFT_01–05`: Vaulted City Storm Loft, Underwater Ocean Penthouse + Gliding Manta Ray, Alpine Blizzard Aurora Chalet, Tokyo Cedar Tatami Rain Loft, Golden LED Cove Loft).
>   3. **Pillar 3 — 5× Original Cozy 2D Cartoon Storm Sanctuaries (`7–8s · 1440×2560 @ 30fps · 0 cr · native storm + Snowfall`):** 100% original non-train settings with dry interiors (`V2_TOON_01–05`: Rooftop Hero Clubhouse + Emerald-Eyed Sorcerer, Retro Brass Submarine + Blinking Abyssal Leviathan, 90s Attic Fort + Rooftop Giant on Skylight, Mountain Firetower + Blizzard Yeti, 1950s Midnight Diner + Emerald UFO Beam).
>   4. **Pillar 4 — 4× Local GPU Blender Cycles 60fps Masterpieces (`1080×1920 @ 60fps · $0 / 0 cr`):**
>      - `88chimes/lab/double_2d/` (**35s** Obsidian & 18k Gold Doubling Sequel + molten Voronoi cracks + 16-shard shatter)
>      - `88chimes/lab/double_rings_2d/` (**38s** 3-Concentric-Shattering-Platinum-Rings Doubling Sequel in `midnight_jewel`)
>      - `88chimes/lab/magnet_escalation_3d/` (**21s** Sweep #19 `50 → 250 → 1000 Magnet Power`, 968 gunmetal spheres)
>      - `88chimes/lab/chains_escalation_3d/` (**21s** Sweep #19 `18 → 100 → 320 Solid 24k Gold Chains` PBD pile on weathered oak planks)
>   5. **Bonus Pillar 5 — 3× Proven Ultra-Futuristic Dreamcore Top-Up Reels (`14.5s · 1440×2560 @ 30fps · main.m4a · 0 cr`):** 12 new Year-2500 worlds (`V2_DREAMCORE_01–03`) ready to drop straight into `@the.endless.place` (next empty slot **Dec 19 18:30 PT**) or `@near.unreal`.
> - **Pending quick owner action:** Sign into `@unmade.frames` in Chrome whenever convenient so we can upload its saved `unmadeframes/brand/avatar.jpg` + bio (`@near.unreal` profile is already live!).

> **🚀 2026-12-17 NIGHT UPDATE — ALL 30 / 30 ALL-ANIMATED `0-CREDIT` 1440p REELS COMPLETE, QA'd, QUEUED & PUSHED:**
> - **Total Flow Credits Spent: `0`!** All 30 Reels (172 completely unique worlds) were generated free (`Nano Banana 3` / `Nano Banana Pro` + `Veo 3.1 - Lite [Lower Priority]` `4s` & `6s`) and locally GPU-rendered via RIFE v4.26 (`24→30fps`) + Real-ESRGAN `realesr-general-x4v3` (`1440×2560`), with 100% frame-locked cut verification and every visual QA strip checked:
>   1. **`@near.unreal` (`nearunreal/reels/01–10`, ENABLED, `10:00 / 16:00 PT`, Dec 18–22):** **10 / 10 Ultra-Futuristic Dreamcore Reels** (67 unique animated Year-2500 worlds). Flow project: `68fdd005-8ad0-4349-84db-74c64d139df6`.
>   2. **`@unmade.frames` (`unmadeframes/reels/01–10`, ENABLED, `13:30 / 19:30 PT`, Dec 18–22):** **10 / 10 Zero-White Prismatic Retrofuturism Reels** (55 unique animated 1980s chrome/terrazzo/neon worlds). Flow project: `f40bb61f-cb46-457e-a4f1-48d90aca7b16`.
>   3. **`@never.places` (`neverplaces/reels/18–22`, ACTIVE, `11:00 / 17:00 PT`, Dec 20–22) + `@past.the.hill` (`pastthehill/reels/08–12`, ACTIVE, `11:30 / 17:30 PT`, Dec 19–21):** **10 / 10 Uniform `u-style.jpg` Miniature-3D Dreamcore Reels** (50 unique coastal + skyward meadow megastructures; `50/50` zero-error animations using pure native `click` + `type` + `15s` spacing). Flow project: `16678f19-f20a-4844-be2f-db44878a6d83`.
> - **All 30 queued Reels are live to watch with audio on `http://localhost:8780`**, `pytest reelpost` passed (`35/35`), Windows `Downloads` verified `0` leftover files, and everything is pushed to `main`.

> **✅ 2026-12-16 META HIJACK-LOCK FALSE POSITIVE — RESOLVED; ALL 8 ACCOUNTS BACK ONLINE:**
> - **Both `.github/workflows/reels.yml` and `.github/workflows/softspots.yml` are RE-ENABLED and active on GitHub** (`2026-12-16 ~15:37 PT`).
> - **What happened (`2026-12-16` morning PT, between `06:21` and `10:35 PT`):** After the Dec 15 late-night session rebranded 4 linked accounts and bulk-deleted **172 Reels** (`feral.footwork` 53, `offbeat.zoo` 53, `past.the.hill` 57, `never.places` 9), Meta's automated compromise/hijack detector treated it as a suspected account takeover/flipping hack (false positive — not a real policy ban) and:
>   1. **Split all 9 profiles** (the owner's personal account + all 8 content accounts) out of the shared Accounts Center into **separate standalone Meta accounts**.
>   2. **Security-locked `@feral.footwork` and `@past.the.hill`** (*"suspicious activity, locked to keep it safe"* — email verification + password reset required). All accounts were unlocked by the owner on Dec 16 afternoon.
>   3. **Put a 30-day messaging restriction on `@never.places`** under *"prohibited commercial practices"* (spilled over to the owner's personal main account via the shared Accounts Center). **Lifted ~30 minutes after ID verification (`~14:52 PT`)**, confirming it was a false-positive hijack lock.
>   4. **Invalidated all OAuth tokens** (`code 190` on `@feral.footwork` in [Run `49871750118`](https://github.com/BraydenRic/BibleVerseDaily/actions/runs/49871750118) at `10:35 PT`, and on all Facebook Page tokens after clearing the Facebook checkpoint + resetting the Facebook password at `~15:01 PT`).
> - **Resolution (`2026-12-16` ~15:37 PT):**
>   - **All restrictions and checkpoints are cleared** (`@never.places` restriction lifted, all accounts unlocked, Facebook checkpoint cleared). Keep all accounts in their **separate standalone Meta accounts** — **NEVER re-link them** to each other or to the owner's personal Accounts Center.
>   - **All 8 accounts' tokens & GitHub Secrets refreshed and verified live (`8/8` GREEN on `content_publishing_limit` + username/Page checks):**
>     1. **5 Facebook-Page accounts** (`@softspots3`, `@the.endless.place`, `@never.places`, `@the.same.street`, `@88chimes`): fresh extended `FB_USER_TOKEN` (app **Soft Spots Poser**, all 5 Pages + 5 IG accounts intact) → all 5 Page tokens confirmed **`expires: never`**, saved to local git-ignored `.env` files (plus `FB_INSIGHTS_TOKEN` in `endlessplace/.env` for `scripts/reel_stats.py`) and pushed to GitHub Secrets.
>     2. **3 `instagram_login` accounts** (`@feral.footwork`, `@offbeat.zoo`, `@past.the.hill`): fresh 60-day tokens generated in **`Bible at Noon Poster`**, verified live via `graph.instagram.com/v26.0/me` + `content_publishing_limit`, saved to local git-ignored `.env` files, and pushed to `IG_ACCESS_TOKEN_{CHRISTIANITY,ISLAM,HINDUISM}` (Monday's `refresh-token.yml` stays active).
>   - **TikTok & Buffer (`@88chimes`) were unaffected** (separate from Meta); pre-scheduled TikToks continued normally.

> **2026-12-16 Evening Update — 10 Owner-Approved `u-style.jpg` Dreamcore Reels LIVE & 1:1 Flow Video-to-Video Cat-Swap Proven:**
> - **Owner reviewed & culled the Dec 16 overnight sprint:** Kept `01` posted live on all 4 accounts (NEVER bulk-delete posted Reels per 2026-12-16 Meta anti-hijack rule), paused `@feral.footwork` (`02–03` kept) and `@offbeat.zoo` (`02–03` kept), and replaced all unposted Dreamcore queues with **10 brand-new owner-approved `u-style.jpg` creative uniform dreamcore Reels** (`1440×2560`, native `stretch x1.00`, all on `endlessplace/sounds/main.m4a`):
>   1. **`@past.the.hill`** (`pastthehill/reels/02..06`, **ACTIVE**, `11:30 / 17:30 PT`, IG-only): **5 approved Reels through Dec 18 17:30 PT** (`P1–P5`).
>   2. **`@never.places`** (`neverplaces/reels/11..15`, **ACTIVE**, `11:00 / 17:00 PT`, IG + FB Page): **5 approved Reels through Dec 18 17:00 PT** (`N1–N5`).
>   3. **`@feral.footwork`** (`feralfootwork/reels/02..03`, **PAUSED**) & **`@offbeat.zoo`** (`offbeatzoo/reels/02..03`, **PAUSED**): Proven **TRUE 1:1 frame-for-frame Video-to-Video Animal Dance Motion Transfer** inside Google Flow's direct video editor (`/edit/<id>` → `Omni 1.2 Flash` on silent H.264 `<= 15s` adult dance clip + `"Return silent videos"` ON → mux original viral audio at `1.00×` speed — see `docs/google-flow.md`). Ready for owner review of side-by-side proof before unpausing.
> - **Old scripture posting disabled** (`accounts/{christianity,islam,hinduism}.json` set to `"enabled": false`); weekly token refresh (`refresh-token.yml`) stays active so `IG_ACCESS_TOKEN_*` tokens never expire.
> - **ALL active accounts post ≥ 2×/day** (staggered across the day): `@the.endless.place` runs through **Dec 19 12:30 PT** (`7` ready, `10–16`); `@88chimes` IG/FB runs through **Dec 23 12:00 PT** (`22` ready, `07–28`) with TikTok Buffer Free (`07–16`) through **Dec 19 12:00 PT** (top up `17–28` Dec 17–19).

For the AI agent taking over from Claude. You have this repo but not the chat. The owner is moving
to you because the Claude subscription is ending; they talk by voice, so requests can be loose.

Read in this order: this file, `CLAUDE.md` (the owner's standing rules: they apply to you too), then
the doc for the part you touch. `HANDOFF.private.md` (on this PC only, git-ignored) has the account
logins. The old agent's notes on the owner's taste are plain text files in
`~/.claude/projects/-home-lm1-BibleVerseDaily/memory/` (start with `MEMORY.md`).

## 1. The project in one minute

Social accounts that mostly run themselves. GitHub Actions posts to Instagram and Facebook from
queues in this repo. TikTok is scheduled by hand in TikTok Studio through the owner's Chrome.
The goal is growth from short videos that people watch to the end and send to friends.

| Account | What | Posts (Pacific) | Instagram/Facebook queue ends | TikTok ends |
|---|---|---|---|---|
| Soft Spots (`softspots/`) | "pick one" choice Reels | 12:00, 19:00 | Dec 28 (`26` ready) | Dec 26 12:00 |
| The Same Street (`samestreet/`) | clean, uniform dreamcore; **best performer** | 12:00, 18:00 | Dec 24 18:00 (`18` ready) | Dec 24 18:00 |
| The Endless Place (`endlessplace/`) | dreamcore worlds | **12:30, 18:30** | **Dec 19 12:30** (`7` ready) | Dec 22 (1×/day) |
| **88chimes (`88chimes/`)** | satisfying 3D + Elevated-2.5D Blender | 12:00, 16:00, 20:00 | **Dec 23 12:00 (`22` ready, `07–28`)** | **Dec 19 12:00 (`10/10` in Buffer, `07–16`)** |
| **Feral Footwork (`feralfootwork/`)** | Animal Dancing #1 (street/hype, ex-`bibleatnoon`) | **10:30, 16:30** | **PAUSED (`0` queued — cleared for 1:1 viral dance swaps; `01` posted)** | none |
| **Offbeat Zoo (`offbeatzoo/`)** | Animal Dancing #2 (deadpan/exotic, ex-`quranatnoon`) | **13:00, 19:30** | **PAUSED (`0` queued — cleared for 1:1 viral dance swaps; `01` posted)** | none |
| **never.places (`neverplaces/`)** | Dreamcore #1 (`u-style.jpg` uniform ocean dreamcore + Retrofuturism) | **11:00, 17:00** | **Dec 22 11:00 (`9` ready: `14–22`; `01–13` posted)** | Dec 22 (pre-rebrand) |
| **past the hill (`pastthehill/`)** | Dreamcore #2 (`u-style.jpg` uniform sky/hill dreamcore + Retrofuturism) | **11:30, 17:30** | **Dec 21 17:30 (`8` ready: `05–12`; `01–04` posted)** | none |
| **near.unreal (`nearunreal/`)** | **Ultra-Futuristic Dreamcore** (Year-2500 serene megastructures, `0 cr` Veo + 1440p) | **10:00, 16:00** | **Dec 22 16:00 (`10` ready: `01–10`)** | none |
| **unmade.frames (`unmadeframes/`)** | **Zero-White Prismatic Retrofuturism** (1980s chrome/terrazzo, `0 cr` Veo + 1440p) | **13:30, 19:30** | **Dec 22 19:30 (`10` ready: `01–10`)** | none |
| Scripture (`dailyverse/`) | retired Dec 15 night (accounts rebranded above) | disabled | off (`refresh-token.yml` stays active) | none |

The owner said not to worry about the scripture accounts. All 4 `reelpost` accounts + Soft Spots were verified caught up on Dec 15 night (zero overdue slots).

## 2. Immediate next actions (updated Dec 15 night)

- **Done (Dec 15):** Reel 04 (Carol), Reel 05 (Xmas Tree Bells), and Reel 06 (Doubling Balls) are all LIVE on Instagram, Facebook, and TikTok with all links recorded in `88chimes/state.json`. Jingle Bells `faster` v2 was dropped by the owner.
- **Next for `@88chimes` TikTok (starting ~Dec 17–19):** Buffer Free holds 10 rolling scheduled posts (`07–16` through Dec 19 12:00 PT). As slots publish, queue **Reels `17–28`** (`Dec 19 16:00` – `Dec 23 12:00 PT`) into Buffer (`88chimes/PLAYBOOK.md` → Buffer upload recipe).
- **Watch GitHub Actions `reels.yml`:** GitHub occasionally skips/delays cron runs. If a slot passes without posting on IG/FB, run `gh workflow run reels.yml -f mode=scheduled`.

## 3. In progress: short satisfying videos for 88chimes

**Why.** The owner felt the marble videos weren't getting results and asked for simpler satisfying
formats, planned around what makes people stay and send. The research, with real TikTok numbers, is in
`docs/satisfying-research.md`. In short: one rule you understand in a second, a counter, it speeds up,
a payoff, then a seamless loop. Marble races were the weakest format found, so that plan was dropped.

**Three demos were made on Dec 14-15.** Code and exact steps: `88chimes/lab/README.md`.

| Demo | The owner said | State |
|---|---|---|
| 1. "every bounce, it doubles" (`lab/double`) | "extremely good" | **Done and queued:** `88chimes/reels/06`, Instagram + Facebook, Dec 17 12:00. TikTok not scheduled |
| 2. "this bell gets 10% softer every hit" (`lab/bell`) | "not bad" | Preview only, needs fixes |
| 3. "every lap, it goes faster", the ball plays Jingle Bells (`lab/faster`) | "could be improved" | Version 2: owner said "mid, throw it out" (Dec 15). **Dropped** |

**Owner feedback, Dec 15 morning:** FINAL 1 (`double`) and FINAL 2 (`bell` v2) approved; FINAL 2 is
`88chimes/reels/07` (Dec 16 12:00). **Make future videos longer to keep watch time up**: the lab concepts
are all ~12 s; aim for longer builds on new ones.

**Owner verdicts on overnight FINALs (Dec 15):** kept and queued as `88chimes/reels/08-21` (Dec 16 16:00 to
Dec 20 20:00): 5 shatter, 6 race, 7 escape, 8 grow, 10 gravity, 11 sides, 12 magnet, 14 infect, 15 domino
("a bit bright"), 16 survive, 17 laser, 19 canon ("really satisfying"), 21 orbit, 22 moonlight ("really good"), 24 wave ("good concept, execution poor, but that style could have potential"; reels/22, Dec 21 12:00).
Dropped: 3 faster, 4 bestie, 9 sync, 13 song (Fur Elise), 18 chaos, 20 rose. Standing notes from the owner,
**apply to every new video without being told again**: (1) longer, for watch time; (2) better theme and
look (the balls, materials, overall style), 15 felt too bright. **Idea:** the owner loves Moonlight Sonata;
make a longer, more in-depth video built around it later.

**Elevated-2.5D Studio upgrade (Dec 15 afternoon/evening):** built `88chimes/lab/elevated_2d_kit.py`,
`elevated_hud.py`, and `lookdev_2d_themes.py` (3 approved themes: `travertine_studio`, `midnight_jewel`,
`obsidian_gold`; minimal HUD; longer ~20–35 s escalating tension). Approved and queued as `88chimes/reels/23–28`
(`Dec 21 16:00` – `Dec 23 12:00 PT`): `23` Moonlight Sonata v2 (3D harp), `24` Sword vs Spear Duel,
`25` Growing Ball Gap Trap, `26` Red Grows vs Blue Shrinks, `27` Axe vs Daggers 1-HP Clutch, `28` 1 Red vs
60 Blue Infection. Ready-to-render Batch 2 scripts in `88chimes/lab/`: `double_2d`, `sync_2d`, `laser_2d`
(plus Batch 1 prototypes `race_2d`, `turf_war_2d`, `escape_2d`, `survive_2d`, `dvd_2d`).

**Dropped (Dec 15):** History documentary pilot (`history_pilot/`) was tested and thrown out by the owner;
all repo, lab, and Downloads copies were removed.

**Next steps for `@88chimes`**
1. Top up Buffer Free with Reels `17–28` as slots open after Dec 16–18 (10 rolling slots max on free tier).
2. Review engagement (watch time, sends, comments) on the first Elevated-2.5D posts (`24–28`) and Moonlight v2 (`23`), then render the next winners (`double_2d`, `sync_2d`, `laser_2d`, or fresh variations) before Dec 23.

## 4. Other work that is waiting

- **Soft Spots:** 8 new best-friend Reels (17a-17h) go first; 17a is posted. Nothing to do except watch
  the numbers. The text rules the owner approved are in `softspots/PLAYBOOK.md` (Dec 14): a full
  sentence that sets the scene, a line saying what to pick, and a plain label on every scene.
- **The Same Street:** leave the schedule alone. The three Reels over 1,000 views share one look: blue
  sky, green grass, one impossible object, daylight. Compare around Dec 24, then make the next batch.
  Numbers: `docs/growth-plan.md`, last section.
- **The Endless Place and never.places** need new Reels after Dec 22. Try that blue-sky look on a few.
- **Stats:** `python scripts/reel_stats.py` prints Instagram numbers for every Reel and saves a snapshot
  in `stats/`.
- All `@88chimes` TikTok links (`01–06`) are now recorded in `88chimes/state.json`.

## 5. How posting works

- **Instagram/Facebook, all accounts except Soft Spots:** `reelpost/` + `.github/workflows/reels.yml`. A
  Reel is a folder `<account>/reels/NN/`; `post.json` holds the earliest time.
  `python -m reelpost <account> queue` lists it. `python -m reelpost due` shows what is overdue.
- **Soft Spots:** `.github/workflows/softspots.yml`, posts `softspots/scenes/` in name order.
- **GitHub often starts scheduled runs hours late.** To catch up an overdue post:
  `gh workflow run reels.yml -f mode=scheduled` or `gh workflow run softspots.yml -f scheduled=true`.
  Both post only if a slot is due.
- Instagram randomly rejects uploads. Since Dec 14 the code retries up to 10 times.
- **TikTok:** one account at a time in Chrome via TikTok Studio (`softspots/PLAYBOOK.md` and
  `reelpost/README.md`), EXCEPT **@88chimes** which uses **Buffer Free** (official TikTok Content
  Posting API, `88chimes/PLAYBOOK.md`) because TikTok Studio desktop web silently drops `@88chimes`
  uploads. Check which account is logged in before scheduling in TikTok Studio.
- Pause a workflow with `gh workflow disable <file>`, resume with `enable`.

## 6. Rules that matter most

- **Never post or schedule anything the owner hasn't seen and liked.** New kind of video: show still
  images first. Show only your best version, not a list of options.
- **The repo is public.** Never commit `.env` files, tokens, emails or copyrighted audio.
- Never connect these accounts to the owner's personal Instagram, and **never bundle multiple content accounts into one shared Meta Accounts Center** (keep every Instagram account in its own standalone Meta account with its own password; never create fake personal Facebook profiles — see `docs/growth-plan.md`, `2026-12-16`).
- **Don't scrape Instagram while logged in** (do any Instagram web research logged out in a separate clean profile, light/slow to avoid IP `429`s; Browser MCP is fine for Google Flow and TikTok Studio).
- **NEVER bulk-delete an account's grid or rebrand/rename multiple established accounts in one sitting** (`2026-12-16`: wiping 172 Reels + renaming 3 handles + swapping 4 bios/avatars overnight triggered a false-positive Meta hijack/account-flipping lock across all 9 profiles). If pivoting, start a fresh account or archive gradually.
- `git pull --rebase` before every push: bots push to `main` too.
- Write down what worked and what failed in the matching doc, without being asked.
- You probably can't hear audio. The owner checks sound by ear.
- Keep all the owner's own files in Downloads. Delete only copies you made, once posted or saved.
- Don't write that something is done until you have checked it.
- Don't make copies of a specific account's videos. Use the format, with our own idea and look.

## 7. This PC

- Windows with WSL. Blender 4.5 runs on the Windows side (RTX 4070 Ti SUPER): see any `run.sh` in
  `88chimes/lab/`. Use `~/rifeenv/bin/python` for audio, upscaling and slow motion.
- Secrets are in git-ignored `.env` files in `softspots/`, `samestreet/` and `88chimes/`. GitHub has its
  own copies. The Endless Place and never.places have no local `.env` here; they post through GitHub.
- AI images and video come from Google Flow in Chrome: `docs/google-flow.md`. Images are free, a 3 s clip
  costs 9 credits. Don't waste credits, but they are not the limit.
- Voice notes: the owner's Voice Bridge app. `python3 ~/.antigravity_wait_voice.py --channel "claude"`
  waits for the next note on Claude's channel; ask the owner which channel to use for you.
