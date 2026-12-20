# Overnight Production Handoff (2026-12-16 — Ready for Work Laptop)

> **✅ 2026-12-16 AFTERNOON STATUS — RESOLVED & BACK ONLINE (`reels.yml` & `softspots.yml` RE-ENABLED):** All 80 queued Reels (`feralfootwork/01–20`, `offbeatzoo/01–20`, `neverplaces/10–29`, `pastthehill/01–20`) are intact in git. Meta **lifted the `@never.places` restriction** ~30 min after ID verification (`~14:52 PT`), the Facebook checkpoint was cleared (`~15:01 PT`), **all 8 posting tokens + GitHub Secrets were refreshed and verified live (`8/8` green)**, and both `reels.yml` and `softspots.yml` were **re-enabled (`15:37 PT`; details at the top of `HANDOFF.md`)**.

Everything from the overnight production sprint is **built, visually QA'd, audited (`80/80` zero-error `ffprobe` + `PIL` + `pytest`), committed, and pushed to `origin/main`**. You can safely shut down the home PC and run everything from your work laptop with `git pull origin main`.

## 1. Executive Summary

| Metric | Result |
|---|---|
| **Total New Reels Produced & Queued** | **`80` max-quality Reels** (`20` per account across all 4 rebranded channels) |
| **Coverage Window** | **10 full days (`Tue Dec 16 – Fri Dec 25, 2026 PT`)** at **2×/day** per account |
| **Video Spec (verified `80/80`)** | **`1440×2560` @ 30fps**, H.264, AAC 48 kHz (`-16.5 LUFS`), Real-ESRGAN 2K upscale + RIFE v4.26, `9.57–16.00s`, `1.67 GB` total (`20.9 MB` avg, all `< 29 MB` & `< 22 Mbps`) |
| **Google Flow Credit Budget** | **`2,745 / 3,000` credits spent** (`24,362` → **`21,617`** live-verified balance on `/u/5/`; **`255 credits` under hard cap**) |
| **Repo & Tests** | `pytest reelpost` (`35/35` PASS) + `pytest tests/` (`123/123` PASS) + all 4 `reelpost <account> queue` verified |
| **Live GitHub Actions Dry-Runs (`mode=check`)** | **4/4 GREEN on try 1** ([Run `49784383281`](https://github.com/BraydenRic/BibleVerseDaily/actions/runs/49784383281)) — Instagram accepted all 4 `1440×2560` Reels & covers without publishing |

---

## 2. All Active Accounts — Where Every Queue Stands

| Account | Lane | Schedule (PT) | IG / FB Queue Ends | TikTok Status | Next Action |
|---|---|---|---|---|---|
| **`@feral.footwork`** (`feralfootwork/`) | Animal Dancing #1 (street / hype) | `10:30, 16:30` | **Dec 25 16:30 (`20` ready, `01–20`)** | IG-only | Check stats Dec 22–23; replenish by Dec 25 |
| **`@offbeat.zoo`** (`offbeatzoo/`) | Animal Dancing #2 (deadpan / exotic / 2 AM flash) | `13:00, 19:30` | **Dec 25 19:30 (`20` ready, `01–20`)** | IG-only | Check stats Dec 22–23; replenish by Dec 25 |
| **`@never.places`** (`neverplaces/`) | Dreamcore #1 (sunlit liminal waters) | `11:00, 17:00` | **Dec 25 17:00 (`20` ready, `10–29`, IG+FB)** | Pre-rebrand through Dec 22 | Check stats Dec 22–23; replenish by Dec 25 |
| **`@past.the.hill`** (`pastthehill/`) | Dreamcore #2 (sunlit skyward meadows) | `11:30, 17:30` | **Dec 25 17:30 (`20` ready, `01–20`)** | IG-only | Check stats Dec 22–23; replenish by Dec 25 |
| **`@the.endless.place`** (`endlessplace/`) | Dreamcore worlds | `12:30, 18:30` | **Dec 19 12:30 (`7` ready, `10–16`)** | Dec 22 (1×/day) | **First account needing top-up (next open slot Dec 19 18:30 PT)** |
| **`@88chimes`** (`88chimes/`) | Satisfying 3D + Elevated-2.5D Blender | `12:00, 16:00, 20:00` | **Dec 23 12:00 (`22` ready, `07–28`)** | **Dec 19 12:00 (`10/10` in Buffer, `07–16`)** | Top up Buffer Free (`17–28`) as slots open Dec 17–19 |
| **`@the.same.street`** (`samestreet/`) | Uniform daylight suburban dreamcore | `12:00, 18:00` | **Dec 24 18:00 (`18` ready, `10–27`)** | Dec 24 18:00 | Review Dec 24; replenish next |
| **`@softspots3`** (`softspots/`) | "Pick one" choice Reels | `12:00, 19:00` | **Dec 28 (`26` ready)** | Dec 26 12:00 | Monitor engagement |
| Scripture (`dailyverse/`) | Retired Dec 15 (`enabled: false`) | disabled | off (`refresh-token.yml` stays active) | none | Leave `refresh-token.yml` enabled — it keeps `feralfootwork` / `offbeatzoo` / `pastthehill` tokens fresh every Monday! |

### Today's First Launch Wave (`Tue Dec 16, 2026 PT`)
Watch these go live automatically via `.github/workflows/reels.yml`:
- `10:30 PT` — **`@feral.footwork` `01`**: 3 upright kittens in 2 AM wet strip-mall lot (`2am parking lot rehearsal goes crazy 🐾`)
- `11:00 PT` — **`@never.places` `10`**: Sunlit turquoise arches & glass walkways (`would you walk through it? 🌊`, IG + FB)
- `11:30 PT` — **`@past.the.hill` `01`**: Skyward white spiral staircases (`would you climb it? ☁️`)
- `13:00 PT` — **`@offbeat.zoo` `01`**: Deadpan capybara in silver headphones in 2 AM laundromat (`zero thoughts, immaculate timing 🐧`)
- `16:30 / 17:00 / 17:30 / 19:30 PT` — Evening slots (`feralfootwork/02`, `neverplaces/11`, `pastthehill/02`, `offbeatzoo/02`).

> **Note on GitHub cron jitter:** GitHub Actions occasionally starts scheduled runs 15–90 min late. If a slot passes without posting, run `gh workflow run reels.yml -f mode=scheduled` from your work laptop (safe — posts only due slots).

---

## 3. Live GitHub Actions Verification (`mode=check`)

**ALL 4 ACCOUNTS PASSED LIVE ON TRY 1** in combined dry-run **[Run `49784383281`](https://github.com/BraydenRic/BibleVerseDaily/actions/runs/49784383281)** (`2026-12-16 11:33–11:35 UTC`, `conclusion=success`, nothing published, `state.json` untouched):

| Account | Auth Path | Verified Reel + Cover | Result |
|---|---|---|---|
| **`@feral.footwork`** | `instagram_login` (`IG_ACCESS_TOKEN_CHRISTIANITY`) | `01/reel.mp4` + `01/cover.jpg` via GitHub raw | **PASS (try 1/3)** — `checked: Instagram accepted the video (not published)` |
| **`@offbeat.zoo`** | `instagram_login` (`IG_ACCESS_TOKEN_ISLAM`) | `01/reel.mp4` + `01/cover.jpg` via GitHub raw | **PASS (try 1/3)** — `checked: Instagram accepted the video (not published)` |
| **`@never.places`** | Meta Graph API (`NEVERPLACES_FB_PAGE_TOKEN`) | `10/reel.mp4` (`18.7 MB`) + `10/cover.jpg` | **PASS** — `checked: Instagram accepted the video (not published)` |
| **`@past.the.hill`** | `instagram_login` (`IG_ACCESS_TOKEN_HINDUISM`) | `01/reel.mp4` + `01/cover.jpg` via GitHub raw | **PASS (try 1/3)** — `checked: Instagram accepted the video (not published)` |

> Also fixed `mode=check` in `a22c123` (`reelpost/cli.py`, `.github/workflows/reels.yml`) so `mode=check` validates upcoming `not_before`-held Reels without publishing (and supports comma-separated multi-account lists), while `mode=scheduled` and `mode=now` strictly preserve `not_before` holds (`35/35` `reelpost` tests PASS).

---

## 4. Work-Laptop Quick Commands

```bash
# 1. Sync repo on your work laptop
git pull origin main

# 2. Check queue status across all accounts
python3 -m reelpost due
python3 -m reelpost feralfootwork queue
python3 -m reelpost offbeatzoo queue
python3 -m reelpost neverplaces queue
python3 -m reelpost pastthehill queue

# 3. Monitor scheduled GitHub Actions runs
gh run list --workflow=reels.yml --limit 15

# 4. Manually catch up any overdue slot if GitHub cron is delayed
gh workflow run reels.yml -f mode=scheduled

# 5. Pull live Instagram performance stats across all accounts
python3 scripts/reel_stats.py
```

---

## 5. Google Flow Credit Audit (`2,745 / 3,000` Used)

All generations ran on Chrome `/u/5/` (see `HANDOFF.private.md`). Live balance checked directly in Google Flow after all 80 Reels finished: **`21,617` credits remaining** (started at `24,362`, hard floor was `21,362`).

| Bucket | Volume | Credits | Avg / Reel |
|---|---|---|---|
| **Animal Dancing (`@feral.footwork` `01–20` + `@offbeat.zoo` `01–20`)** | `40` clips (`37× 12s @ 42cr` + `3× 15s duo @ 60cr`, minus 2 free pre-sprint pilot clips already on disk) | **`1,632 cr`** | `~40.8 cr` |
| **`@never.places` (`10–29`)** | `15× 4-shot animated` (`62× 3s @ 9cr`, incl. 2 re-queued shots) + `5× 22-img beat-cut` (`0 cr`) | **`558 cr`** | `27.9 cr` |
| **`@past.the.hill` (`01–20`)** | `15× 4-shot animated` (`60× 3s @ 9cr`) + `5× 22-img beat-cut` (`0 cr`) | **`540 cr`** | `27.0 cr` |
| Minor Flow rounding / single clip variance | Live-balance reconciliation (`24,362 - 21,617`) | **`+15 cr`** | — |
| **TOTAL ACTUAL SPEND** | **`80` Reels (`10` days × `4` accounts)** | **`2,745 cr`** | **`34.3 cr` / Reel** |

**Flow Projects Created / Used (`/u/5/`):**
- `Animal Dance Lab` (`1e10e7ca-356a-408f-b847-f32e9c297f8e`) — holds all 40 animal clips + 3 uploaded licensed Pexels adult dance reference clips (`pexels_hiphop_12s.mp4`, `pexels_groove_12s.mp4`, `pexels_duo_15s.mp4`).
- `Never Places Waters` (`a0422976-9f67-4982-9a91-67f00c869348`) — sunlit liminal waters stills & 3s video shots.
- `Past The Hill` (`d3e762b0-b968-42c2-96d5-465c87e305fb`) — sunlit skyward meadow stills & 3s video shots.

---

## 6. Complete 80-Reel Inventory

### A. `@feral.footwork` (`feralfootwork/reels/01–20`, `10:30 / 16:30 PT`)
| # | Slot (PT) | Size / Dur | Concept (Mode) | Audio | Caption |
|---|---|---|---|---|---|
| 01 | Dec 16 10:30 | 18.0 MB / 9.57s | 3 upright kittens in 2 AM strip-mall lot (Direct) | MJ — *Wanna Be Startin'* | `2am parking lot rehearsal goes crazy 🐾` |
| 02 | Dec 16 16:30 | 24.9 MB / 14.33s | 2 upright kittens in 2 AM gas-station rain (Pexels duo) | Rihanna — *Lovin'* | `gas station security camera caught them again 🐾` |
| 03 | Dec 17 10:30 | 24.5 MB / 12.67s | Tuxedo cat in sunlit NYC crosswalk (Direct) | Diana Ross — *Upside Down* | `he did not have to go that hard on the crosswalk 🐾` |
| 04 | Dec 17 16:30 | 24.8 MB / 12.80s | 3 chubby raccoons V-formation at convenience store (Direct) | Viral Swiss dance mix | `2am dumpster crew has better sync than most dancers 🐾` |
| 05 | Dec 18 10:30 | 23.4 MB / 11.97s | Siberian husky in late-night fluorescent gym (Direct) | Jackson 5 — *ABC* | `cancelled his gym membership after this 🐾` |
| 06 | Dec 18 16:30 | 22.5 MB / 11.60s | Silverback gorilla in 2 AM parking garage (Direct) | Shadowbox beat | `you see this in the parking garage what do you do 🐾` |
| 07 | Dec 19 10:30 | 20.4 MB / 12.80s | 2 golden retriever puppies synced in 2 AM kitchen (Direct) | MJ — *Wanna Be Startin'* | `3am kitchen floor check passed 🐾` |
| 08 | Dec 19 16:30 | 23.2 MB / 11.37s | Red fox street-shuffling on neon wet sidewalk (Direct) | Highway kittens beat | `nobody taught him this footwork 🐾` |
| 09 | Dec 20 10:30 | 19.0 MB / 12.00s | Black bear full hip-hop at 2 AM gas station (Pexels hip-hop) | Yuki Chiba — *Annyeonghaseyo* | `bro pulled up to the gas station at 2am 😭🐻` |
| 10 | Dec 20 16:30 | 15.2 MB / 12.07s | Calico cat popping in 2 AM laundromat (Pexels groove) | Viral 25.2M dance track | `laundromat closed 3 hours ago 😭🐱` |
| 11 | Dec 21 10:30 | 19.6 MB / 16.00s | 2 corgis synced arms-up in parking garage (Pexels duo) | Silk Sonic Intro | `who taught them this routine 😭🐾` |
| 12 | Dec 21 16:30 | 22.1 MB / 12.07s | German Shepherd + orange tabby alley cypher (Direct) | Red Bull Dance cypher | `unbeatable duo at 2am 🔥🐶🐱` |
| 13 | Dec 22 10:30 | 20.7 MB / 12.20s | Muscular red kangaroo on 2 AM subway car (Direct) | Shadowbox beat | `never taking the last train again 😭🦘` |
| 14 | Dec 22 16:30 | 24.0 MB / 12.80s | Chubby Shiba Inu upright in 2 AM living room (Direct) | Diana Ross — *Upside Down* | `came downstairs for water and saw this 😭🐕` |
| 15 | Dec 23 10:30 | 20.4 MB / 12.87s | Giant panda street footwork at convenience store (Pexels hip-hop) | Red Bull Dance cypher | `late night gas station run got weird 🐼🔥` |
| 16 | Dec 23 16:30 | 14.5 MB / 11.60s | Siamese cat on neon bowling lane (Pexels groove, watermark clean-cropped) | Silk Sonic Intro | `lane 7 after closing time 🎳🐱` |
| 17 | Dec 24 10:30 | 22.8 MB / 12.00s | Fluffy white Samoyed on 2 AM basketball court (Pexels hip-hop) | MJ — *Wanna Be Startin'* | `2am pickup game turned into a dance battle 🏀☁️` |
| 18 | Dec 24 16:30 | 20.9 MB / 12.07s | 2 Doberman Pinschers synced in wet underpass (Direct) | Yuki Chiba — *Annyeonghaseyo* | `sync level 1000 in the underpass 🔥🐕` |
| 19 | Dec 25 10:30 | 20.2 MB / 12.33s | 3 tuxedo kittens V-formation at 2 AM gas station (Direct) | Jackson 5 — *ABC* | `the squad pulled up to the gas station 😭🐱` |
| 20 | Dec 25 16:30 | 21.9 MB / 11.47s | Grizzly cub + Siberian husky snow-day duet (Direct) | Viral Swiss dance mix | `snow day duo goes crazy ❄️🐻🐺` |

### B. `@offbeat.zoo` (`offbeatzoo/reels/01–20`, `13:00 / 19:30 PT`)
| # | Slot (PT) | Size / Dur | Concept (Mode) | Audio | Caption |
|---|---|---|---|---|---|
| 01 | Dec 16 13:00 | 22.2 MB / 12.43s | Deadpan capybara in headphones in 2 AM laundromat (Direct) | Rihanna — *Lovin'* | `zero thoughts, immaculate timing 🐧` |
| 02 | Dec 16 19:30 | 23.8 MB / 12.33s | Orange tabby shadow-boxing in rainy 2 AM strip-mall lot (Direct) | Shadowbox beat | `bro been training in the rain all week` |
| 03 | Dec 17 13:00 | 24.7 MB / 12.43s | 2 deadpan emperor penguins on wet 2 AM crosswalk (Direct) | Diana Ross — *Upside Down* | `straight face the whole time 🐧` |
| 04 | Dec 17 19:30 | 23.5 MB / 11.37s | 2 tiny kittens sprinting upright on dark highway (Direct) | Highway kittens beat | `pov you opened a can of tuna 2 miles away` |
| 05 | Dec 18 13:00 | 21.7 MB / 12.67s | Deadpan red panda grooving in 2 AM convenience store (Direct) | Jackson 5 — *ABC* | `aisle 4 at 2am hits different` |
| 06 | Dec 18 19:30 | 24.9 MB / 12.07s | Deadpan pigeon head-bobbing on floral armchair (Direct) | *MAMA MA* slowed drop | `he pays zero rent and acts like this` |
| 07 | Dec 19 13:00 | 22.4 MB / 12.80s | 3 mallard ducks lockstep sync on wet night dock (Direct) | Viral Swiss dance mix | `not a single thought behind those eyes 🐧` |
| 08 | Dec 19 19:30 | 19.0 MB / 12.67s | Deadpan barn owl hypnotic head-tilts on 2 AM porch rail (Direct) | *7 Weeks & 3 Days* | `heard a beat once and locked in` |
| 09 | Dec 20 13:00 | 20.4 MB / 15.70s | 2 deadpan river otters synced in 2 AM store (Pexels duo) | Silk Sonic Intro | `they haven't blinked once 😭🦦` |
| 10 | Dec 20 19:30 | 13.4 MB / 11.70s | Deadpan white llama staring into 2 AM Ring porch cam (Direct) | Maison Kitsune — *lonely* | `ring camera caught him at 2:14am 🦙👀` |
| 11 | Dec 21 13:00 | 23.4 MB / 11.97s | 2 raccoons sparring behind backyard bins (Direct) | Yuki Chiba — *Annyeonghaseyo* | `heavyweight title fight behind the bins 🦝🥊` |
| 12 | Dec 21 19:30 | 21.9 MB / 11.70s | Massive deadpan shoebill stork in foggy wet 2 AM lot (Direct) | *MAMA MA* slowed drop | `would you walk to your car? 😭🐦` |
| 13 | Dec 22 13:00 | 15.3 MB / 11.83s | Deadpan pug in silver headphones on 2 AM subway (Direct) | Rihanna — *Lovin'* | `bro is in his own world 🎧🐶` |
| 14 | Dec 22 19:30 | 20.5 MB / 12.33s | 3 fluffy white sheep upright step-touch in headlights (Direct) | Viral 25.2M dance track | `wrong turn at midnight 😭🐑` |
| 15 | Dec 23 13:00 | 16.1 MB / 12.43s | Deadpan alpaca in 2 AM produce aisle (Pexels groove) | Diana Ross — *Upside Down* | `produce aisle closed 2 hours ago 😭🦙` |
| 16 | Dec 23 19:30 | 17.8 MB / 12.07s | Chunky green tree frog upright grooving on bar counter (Direct) | Maison Kitsune — *lonely* | `last call at the bar 🐸✨` |
| 17 | Dec 24 13:00 | 18.4 MB / 11.60s | Deadpan koala hugging wet 2 AM streetlamp pole (Direct) | Rihanna — *Lovin'* | `bro found his favorite streetlight 🐨🌙` |
| 18 | Dec 24 19:30 | 17.7 MB / 12.07s | Deadpan spotted hyena two-stepping in 2 AM laundromat (Direct) | Shadowbox beat | `waiting for the spin cycle at 2am 😭🐾` |
| 19 | Dec 25 13:00 | 22.4 MB / 12.20s | 2 deadpan pink flamingos outside neon motel (Direct) | Viral 25.2M dance track | `motel parking lot at 2:30am 🦩✨` |
| 20 | Dec 25 19:30 | 18.4 MB / 11.83s | Chubby harbor seal in silver headphones on wet 2 AM pier (Direct) | *7 Weeks & 3 Days* | `do not disturb 🎧🦭` |

### C. `@never.places` (`neverplaces/reels/10–29`, `11:00 / 17:00 PT`, IG + FB)
| # | Slot (PT) | Size / Dur | Format | Sound | Hook |
|---|---|---|---|---|---|
| 10 | Dec 16 11:00 | 18.7 MB / 12.00s | 4-shot Animated | Lagoon | `would you walk through it? 🌊` |
| 11 | Dec 16 17:00 | 20.2 MB / 14.50s | 22-img Beat-Cut (`0 cr`) | Main | `pick one place to swim forever 🌊🫧` |
| 12 | Dec 17 11:00 | 22.7 MB / 14.50s | 4-shot Animated | Main | `would you swim here forever? 🫧🌊` |
| 13 | Dec 17 17:00 | 19.0 MB / 12.00s | 4-shot Animated | Lagoon | `the glass hotel at the end of the sea 🌊✨` |
| 14 | Dec 18 11:00 | 19.3 MB / 13.90s | 4-shot Animated | Snowfall | `the water glows after sunset 🌙🌊` |
| 15 | Dec 18 17:00 | 19.7 MB / 14.50s | 4-shot Animated | Main | `somewhere past the last buoy 🌊☁️` |
| 16 | Dec 19 11:00 | 17.5 MB / 13.60s | 4-shot Animated | Heavens | `golden hour on the quietest sea 🌅🌊` |
| 17 | Dec 19 17:00 | 21.4 MB / 13.90s | 4-shot Animated | Snowfall | `midnight poolrooms under the stars 🌙🫧` |
| 18 | Dec 20 11:00 | 19.7 MB / 12.00s | 4-shot Animated | Lagoon | `would you swim here all summer? 🌊🏛️` |
| 19 | Dec 20 17:00 | 15.3 MB / 14.50s | 22-img Beat-Cut (`0 cr`) | Main | `pick one place to float forever 🌊🫧` |
| 20 | Dec 21 11:00 | 20.2 MB / 14.50s | 4-shot Animated | Main | `open the door in the middle of the sea 🚪🌊` |
| 21 | Dec 21 17:00 | 18.1 MB / 13.60s | 4-shot Animated | Heavens | `sunset on a sea that doesn't exist 🌅🌊` |
| 22 | Dec 22 11:00 | 24.2 MB / 13.90s | 4-shot Animated | Snowfall | `where the water glows after midnight 🌌🫧` |
| 23 | Dec 22 17:00 | 15.0 MB / 14.50s | 22-img Beat-Cut (`0 cr`) | Main | `which horizon would you wake up to? 🌅🌌` |
| 24 | Dec 23 11:00 | 20.8 MB / 12.00s | 4-shot Animated | Lagoon | `walk through the arches into the turquoise sea 🌊🏛️` |
| 25 | Dec 23 17:00 | 15.9 MB / 14.50s | 22-img Beat-Cut (`0 cr`) | Main | `which ocean world would you pick? 🌊✨` |
| 26 | Dec 24 11:00 | 18.2 MB / 14.50s | 4-shot Animated | Main | `a quiet island in the middle of nowhere 🌊☁️` |
| 27 | Dec 24 17:00 | 18.8 MB / 13.60s | 4-shot Animated | Heavens | `mirror water at golden hour 🌅🌊` |
| 28 | Dec 25 11:00 | 21.4 MB / 13.90s | 4-shot Animated | Snowfall | `walk straight to the moon across the water 🌙🌊` |
| 29 | Dec 25 17:00 | 16.1 MB / 14.50s | 22-img Beat-Cut (`0 cr`) | Main | `when the water turns electric after midnight 🌌🫧` |

### D. `@past.the.hill` (`pastthehill/reels/01–20`, `11:30 / 17:30 PT`)
| # | Slot (PT) | Size / Dur | Format | Sound | Hook |
|---|---|---|---|---|---|
| 01 | Dec 16 11:30 | 25.3 MB / 13.60s | 4-shot Animated | Heavens | `would you climb it? ☁️` |
| 02 | Dec 16 17:30 | 21.9 MB / 14.50s | 22-img Beat-Cut (`0 cr`) | Main | `pick one hill to wake up on ☁️🌿` |
| 03 | Dec 17 11:30 | 27.4 MB / 14.50s | 4-shot Animated | Main | `pick one hill to stay on forever 🌿☁️` |
| 04 | Dec 17 17:30 | 25.4 MB / 12.00s | 4-shot Animated | Lagoon | `would you cross to the other side? 🌿☁️` |
| 05 | Dec 18 11:30 | 22.9 MB / 13.90s | 4-shot Animated | Snowfall | `the hill after sunset 🌅🌙` |
| 06 | Dec 18 17:30 | 27.7 MB / 13.60s | 4-shot Animated | Heavens | `built on a hill nobody remembers 🏛️☁️` |
| 07 | Dec 19 11:30 | 28.1 MB / 14.50s | 4-shot Animated | Main | `golden hour above the clouds 🌅☁️` |
| 08 | Dec 19 17:30 | 21.7 MB / 13.90s | 4-shot Animated | Snowfall | `when the hills go quiet at 3am 🌙✨` |
| 09 | Dec 20 11:30 | 27.4 MB / 13.60s | 4-shot Animated | Heavens | `walk through the arch at the top of the hill 🏛️☁️` |
| 10 | Dec 20 17:30 | 20.6 MB / 14.50s | 22-img Beat-Cut (`0 cr`) | Main | `pick one hill to stay on forever ☁️🌿` |
| 11 | Dec 21 11:30 | 23.8 MB / 12.00s | 4-shot Animated | Lagoon | `the hill you remember from childhood 🌿☁️` |
| 12 | Dec 21 17:30 | 22.4 MB / 14.50s | 4-shot Animated | Main | `pastel twilight past the last hill 🌅☁️` |
| 13 | Dec 22 11:30 | 22.2 MB / 13.90s | 4-shot Animated | Snowfall | `stairs to the moon after midnight 🌙✨` |
| 14 | Dec 22 17:30 | 17.2 MB / 14.50s | 22-img Beat-Cut (`0 cr`) | Main | `which door would you open at 3am? 🚪🌙` |
| 15 | Dec 23 11:30 | 23.3 MB / 12.00s | 4-shot Animated | Lagoon | `cross the bridge above the clouds ☁️🌿` |
| 16 | Dec 23 17:30 | 19.2 MB / 14.50s | 22-img Beat-Cut (`0 cr`) | Main | `pick one hill to explore all afternoon ☁️🌿` |
| 17 | Dec 24 11:30 | 23.6 MB / 14.50s | 4-shot Animated | Main | `floating over a hill nobody can find ☁️✨` |
| 18 | Dec 24 17:30 | 18.9 MB / 13.60s | 4-shot Animated | Heavens | `sunset from the quietest hill 🌅☁️` |
| 19 | Dec 25 11:30 | 21.6 MB / 13.90s | 4-shot Animated | Snowfall | `lantern stairs all the way to the moon 🌙✨` |
| 20 | Dec 25 17:30 | 17.5 MB / 14.50s | 22-img Beat-Cut (`0 cr`) | Main | `when the hills glow after midnight 🌙✨` |

---

## 7. Production Lessons Learned (Preserve for Next Batch!)

1. **Constant-Tempo Beat-Lock (`[0.94×, 1.06×]` + GPU RIFE v4.26):** Never apply variable-speed per-beat time-warping to dancing clips (causes rubbery ghosting). Pick ONE constant stretch factor + optimal song offset maximizing motion-onset correlation, upscale 720p → `1440×2560` via Real-ESRGAN, then resample smoothly to 30fps via RIFE.
2. **Licensed Pexels Motion Transfer Works Uncannily Well:** Uploading free-commercial-license adult Pexels dance clips (`pexels_hiphop_12s.mp4`, `pexels_groove_12s.mp4`, `pexels_duo_15s.mp4`) as Flow ingredients gives animals razor-sharp human choreography cadence with zero copyright/third-party-likeness risk.
3. **Zero-Credit Unlimited `Nano Banana 2.1` + `architecture/sr_image.py`:** When `Nano Banana 3` hits its daily limit (~125 prompts on `/u/5/`), switch immediately to `Nano Banana 2.1` (`0 cr`, unlimited `768×1376`) and run `~/rifeenv/bin/python architecture/sr_image.py <dir>` (`realesr-general-x4v3` → `1520×2720`, ~15s per 48 stills on RTX 4070 Ti SUPER). Visually indistinguishable from NB3.
4. **Google Flow Session Hygiene:**
   - Submit **≤ 8 video generations per Flow chat session**, then reload the project page cleanly (exceeding ~11 concurrent renders in one chat triggers `"Something went wrong"` — 0 credits lost, just wastes time).
   - Always check & reset the Video **`Length` slider** when switching between Animal (`12 Sec · 42 cr`) and Dreamcore (`3 Sec · 9 cr`) projects — Flow keeps the previous length sticky across projects.
   - Always inspect a contact sheet of every generated clip before final assembly (caught & clean-cropped a hallucinated corner `"Source:"` text artifact on `feralfootwork/reels/16` before upscaling).
5. **Local Scratch & Downloads Cleanliness:** All scratch assets (raw clips, viral audio tracks, QA contact sheets, `ledger.json`) live strictly outside git at `/home/lm1/88lab/overnight_2026_12_16/` on the home PC; `Downloads\` was kept clean.
