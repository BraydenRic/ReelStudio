# Rebrand & 2×/Day Upgrade Handoff (`REBRAND_HANDOFF.md`)

> **✅ 2026-12-16 UPDATE (FALSE-POSITIVE HIJACK LOCK RESOLVED — ALL 8 ACCOUNTS BACK ONLINE; READ `HANDOFF.md`):** The late-night bulk deletion of 172 Reels + 4-account rebrand triggered Meta's automated compromise/hijack detector the next morning (false positive — not a real policy ban): all 9 profiles were split into separate standalone Meta accounts, `@feral.footwork` and `@past.the.hill` were security-locked, and `@never.places` received a 30-day *"prohibited commercial practices"* messaging restriction (spilled to the personal account). By `15:37 PT`, all accounts were unlocked, Meta **lifted the restriction ~30 minutes after ID verification**, the Facebook checkpoint was cleared, **all 8 posting tokens + GitHub Secrets were refreshed and verified green (`8/8`)**, and both `reels.yml` and `softspots.yml` were **re-enabled**. **Rules going forward: keep accounts in separate Meta accounts, never bulk-delete grids / overnight-rebrand multiple accounts in one sitting, and don't scrape Instagram while logged in.**

**Completed:** 2026-12-15 late night Pacific — **ALL 4 account rebrands are 100% LIVE on Instagram, ALL old off-brand grids are wiped clean, ALL 3 repurposed scripture accounts are wired into `reelpost` + `.github/workflows/reels.yml`, and EVERY active account in the repo now posts at least 2×/day on staggered schedules.**

This document is written specifically for the viral Reel generation session taking over content production & scheduling for these accounts.

---

## 1. Master Mapping: The 4 Rebranded Accounts (Ready for New Reels!)

All 4 accounts are **already live, rebranded, enabled (`"enabled": true`), and waiting for their first new Reels** (empty queues are handled cleanly by `reelpost due` and `reelpost wait` — the moment you push `reels/NN/reel.mp4` to `main`, GitHub Actions `reels.yml` automatically starts posting 2×/day).

| # | Old Account | New IG Handle & Display Name | Repo Folder | Content Lane | Post Times (PT, 2×/day) | Platforms & Auth | GitHub Secrets Used | First Reel Folder to Create |
|---|---|---|---|---|---|---|---|---|
| 1 | `bibleatnoon` (`christianity`) | **`@feral.footwork`** (`Feral Footwork`) | `feralfootwork/` | **Animal Dancing #1** (Street / Hype) | **`10:30`, `16:30`** | **IG only** (`instagram_login`) | `IG_USER_ID_CHRISTIANITY`, `IG_ACCESS_TOKEN_CHRISTIANITY` | **`feralfootwork/reels/01/`** |
| 2 | `quranatnoon` (`islam`) | **`@offbeat.zoo`** (`Offbeat Zoo`) | `offbeatzoo/` | **Animal Dancing #2** (Deadpan / Smooth / Exotic) | **`13:00`, `19:30`** | **IG only** (`instagram_login`) | `IG_USER_ID_ISLAM`, `IG_ACCESS_TOKEN_ISLAM` | **`offbeatzoo/reels/01/`** |
| 3 | `never.places` (kept handle) | **`@never.places`** (`never places`) | `neverplaces/` | **Dreamcore #1** (Sunlit Liminal Waters) | **`11:00`, `17:00`** | **IG + FB Page** (`facebook_page`) | `NEVERPLACES_IG_USER_ID`, `NEVERPLACES_FB_PAGE_ID`, `NEVERPLACES_FB_PAGE_TOKEN` | **`neverplaces/reels/10/`** *(01–09 in `state.json`)* |
| 4 | `gitaatnoon` (`hinduism`) | **`@past.the.hill`** (`past the hill`) | `pastthehill/` | **Dreamcore #2** (Sunlit Skyward Meadows) | **`11:30`, `17:30`** | **IG only** (`instagram_login`) | `IG_USER_ID_HINDUISM`, `IG_ACCESS_TOKEN_HINDUISM` | **`pastthehill/reels/01/`** |

### Live Profile Changes Already Verified on Instagram (Zero Manual Work Needed!)
- **`@feral.footwork`** (IG ID `17841458868136012`): Handle changed ✅ · Display Name `Feral Footwork` ✅ · Avatar `feralfootwork/brand/profile.jpg` (fluffy tuxedo cat in tiny dark oval sunglasses mid-hip-hop freeze on sunset crosswalk) ✅ · Bio `untrained. still on beat. 🐾` ✅ · All 53 old Bible verse Reels deleted (`0` remaining) ✅
- **`@offbeat.zoo`** (IG ID `17841417122041875`): Handle changed ✅ · Display Name `Offbeat Zoo` ✅ · Avatar `offbeatzoo/brand/profile.jpg` (deadpan capybara in retro silver over-ear headphones against pastel sky blue) ✅ · Bio `zero thoughts. immaculate timing. 🐧` ✅ · All 53 old Quran verse Reels deleted (`0` remaining) ✅
- **`@never.places`** (IG ID `17841454861140627`): Handle kept `@never.places` (avoids Meta FB Page rename rejection) ✅ · Display Name `never places` ✅ · Avatar `neverplaces/brand/profile.jpg` updated on **BOTH Instagram AND Facebook Page** (solitary pure-white archway standing in crystal turquoise shallow water under bright cerulean sky & sculpted cumulus clouds) ✅ · Bio `places you almost remember 🌊` ✅ · All 9 old mixed-theme IG Reels deleted (`0` remaining) ✅ · Old pre-rebrand queued folders `10–16` safely moved to `neverplaces/pre_rebrand_queue/` so no off-brand Reels fire ✅
- **`@past.the.hill`** (IG ID `17841415865939791`): Handle changed ✅ · Display Name `past the hill` ✅ · Avatar `pastthehill/brand/profile.jpg` (solitary white spiral staircase rising off a lush sunlit emerald hill straight into a sculpted cumulus cloud against deep summer blue sky) ✅ · Bio `somewhere past the last hill ☁️` ✅ · All 57 old Gita verse Reels deleted (`0` remaining) ✅
- **Old scripture posting retired safely:** `accounts/{christianity,islam,hinduism}.json` are all set to `"enabled": false` (so `.github/workflows/daily-post.yml` posts nothing), while `.github/workflows/refresh-token.yml` stays active and automatically refreshes `IG_ACCESS_TOKEN_{CHRISTIANITY,ISLAM,HINDUISM}` every Monday forever.
- **No TikToks for the 3 repurposed scripture accounts:** Per user direction, skip creating TikToks for `@feral.footwork`, `@offbeat.zoo`, and `@past.the.hill`. *(Note: `@never.places` still has its existing TikTok login in git-ignored `HANDOFF.private.md` with pre-rebrand posts scheduled through Dec 22 if you ever want to swap/clear them later.)*

---

## 2. Distinct Creative Briefs (How to Keep Every Account Separate & Safe)

Meta penalizes groups of accounts that post near-identical content or copy the same hooks. Keep each account strictly inside its own lane:

### A. Animal Dancing #1 — `@feral.footwork` (`feralfootwork/`)
- **Vibe:** High-energy, punchy, street/hype animal dancers — cats, dogs, huskies, raccoons, bears, gorillas, foxes replacing human dancers in real-world viral street, hip-hop, gym, parking-lot, living-room, or alley dance clips via Google Flow motion transfer / character swap.
- **Look:** Authentic handheld phone-cam / street lighting, realistic fur & shadows matching the original footage, zero corny meme text borders or glossy plastic CGI.
- **Default caption:** `untrained, still on beat 🐾` (override per Reel with short, dry one-liners in `caption.txt`, e.g. `nobody taught him this`, `he did not have to go that hard 🐾`).
- **Playbook:** `feralfootwork/PLAYBOOK.md`

### B. Animal Dancing #2 — `@offbeat.zoo` (`offbeatzoo/`)
- **Vibe:** Deadpan, smooth, absurd, chill exotic animals & synchronized duos — capybaras, penguins, red pandas, ducks, frogs, otters, llamas, owls keeping completely straight faces while hitting smooth/groovy viral dance trends or 2-dancer choreography via Google Flow.
- **Separation from `@feral.footwork`:** Never post the same source dance video or same animal cast across both accounts. `@feral.footwork` = hype/street/unhinged energy; `@offbeat.zoo` = deadpan/smooth/chill/exotic energy.
- **Default caption:** `zero thoughts, immaculate timing 🐧` (override per Reel in `caption.txt`, e.g. `straight face the whole time`, `not a single thought behind those eyes 🐧`).
- **Playbook:** `offbeatzoo/PLAYBOOK.md`

### C. Dreamcore #1 — `@never.places` (`neverplaces/`)
- **Vibe:** **Sunlit Liminal Waters & Glass Horizons** — high-definition daylight surrealism built on the same bright-sky engagement DNA that made `@the.same.street` hit 1,580+ views/Reel, but strictly in a **water / pool / coastal / glass** world: mirror-like turquoise shallow oceans, impossible glass piers & sunken staircases, solitary white archways/doorways rising from calm water, sunlit pastel poolrooms open to towering summer cumulus skies.
- **Separation from `@the.same.street` & `@past.the.hill`:** No suburban street rows (`@the.same.street` owns that), no grassy hills (`@past.the.hill` owns that). `@never.places` = **water, glass, turquoise horizons, sky reflections**.
- **Quality standard:** Follow `samestreet/PLAYBOOK.md` ("Best-quality pipeline"): 720p Original clips from Flow → Real-ESRGAN `1440×2560` + RIFE v4.26 slow-mo, or native `1440×2560` beat-cut stills; lead with a sendable/curiosity hook (`"would you walk through it?"`, `"pick one place to swim forever"`).
- **Default caption:** `places you almost remember 🌊`
- **Playbook:** `neverplaces/PLAYBOOK.md`

### D. Dreamcore #2 — `@past.the.hill` (`pastthehill/`)
- **Vibe:** **Sunlit Skyward Meadows & Solitary Horizons** — sweeping emerald-green hills, alpine grass plateaus, and sheer sunlit ridges under vivid summer cerulean skies with towering sculpted cumulus clouds and ONE impossible solitary landmark (floating white spiral staircases, lone doorways on ridges, cloud-bridges, isolated pastel observatories/towers, solitary swings suspended from clouds).
- **Separation from `@the.same.street` & `@never.places`:** No repetitive suburban house rows (`@the.same.street`), no water/pools (`@never.places`). `@past.the.hill` = **open emerald hills, sheer skies, towering clouds, one solitary impossible structure**.
- **Quality standard:** Same `samestreet/PLAYBOOK.md` max-quality `1440×2560` pipeline (mix animated + beat-cut Reels across the `11:30` and `17:30` slots, with sendable curiosity hooks).
- **Default caption:** `somewhere past the last hill ☁️`
- **Playbook:** `pastthehill/PLAYBOOK.md`

---

## 3. Exact Workflow for Queuing & Scheduling Reels

### Folder Structure per Reel
For any of the 4 accounts (`feralfootwork`, `offbeatzoo`, `neverplaces`, `pastthehill`):

```text
<account>/reels/NN/
  reel.mp4          # Required: H.264, AAC 48 kHz, <25 Mbps peak (-maxrate 22M -bufsize 11M), 9:16 (1080x1920 or 1440x2560)
  caption.txt       # Optional: overrides account.json default caption (keep <= 2200 chars, <= 30 hashtags)
  cover.jpg         # Optional: 9:16 JPEG (<8 MB), becomes Instagram cover_url (recommended!)
  post.json         # Optional: {"not_before": "2026-12-16T10:30"} (America/Los_Angeles) to pin an exact slot
```

### Critical Technical Notes for `instagram_login` Accounts (`feralfootwork`, `offbeatzoo`, `pastthehill`)
1. **New `reelpost` auth mode (`"auth": "instagram_login"`):** Added in `reelpost/account.py`, `reelpost/meta.py`, and `reelpost/cli.py`. Instead of `rupload.facebook.com`, it publishes to `https://graph.instagram.com/v26.0` using each account's existing `IG_USER_ID_*` + `IG_ACCESS_TOKEN_*` GitHub Secrets and passes `video_url = https://raw.githubusercontent.com/BraydenRic/ReelStudio/main/<account>/reels/NN/reel.mp4` (plus `cover_url` if `cover.jpg` exists).
2. **ALWAYS `git push origin main` BEFORE posting or running `--check`:** Instagram's servers pull both `reel.mp4` and `cover.jpg` straight from `raw.githubusercontent.com/.../main/...`.
3. **Never touch `accounts/{christianity,islam,hinduism}.json`:** Leaving them `"enabled": false` keeps `daily-post.yml` silent while keeping `refresh-token.yml` refreshing all 3 Instagram tokens every Monday.
4. **Always `git pull --rebase origin main` before pushing** because GitHub bots commit `*/state.json` after every post.

### Verification & Dry-Run Commands
```bash
# Check every account's queue & next slots
python3 -m reelpost feralfootwork queue
python3 -m reelpost offbeatzoo queue
python3 -m reelpost neverplaces queue
python3 -m reelpost pastthehill queue
python3 -m reelpost due

# Run full test suites (both must pass before pushing!)
python3 -m pytest -q reelpost
python3 -m pytest -q tests/

# Dry-run test on GitHub Actions AFTER pushing a Reel folder (uploads & processes on IG, publishes NOTHING):
gh workflow run reels.yml -f account=feralfootwork -f mode=check

# Trigger a scheduled catch-up if GitHub delays a cron run:
gh workflow run reels.yml -f mode=scheduled
```

---

## 4. Full Network Status: ALL Active Accounts Now ≥ 2×/Day (Staggered PT Slots)

Every single active video account across the entire repo now posts **2–3×/day** with staggered slot times so Meta never sees synchronized burst posts:

| Account | Folder | Cadence (PT) | IG / FB Queue Status | TikTok Status |
|---|---|---|---|---|
| **@feral.footwork** | `feralfootwork/` | **2×/day** (`10:30, 16:30`) | **0 ready** — waiting for `reels/01/` | None (skipped by user) |
| **@never.places** | `neverplaces/` | **2×/day** (`11:00, 17:00`) | **0 ready** — waiting for `reels/10/` | Pre-rebrand through Dec 22 |
| **@past.the.hill** | `pastthehill/` | **2×/day** (`11:30, 17:30`) | **0 ready** — waiting for `reels/01/` | None (skipped by user) |
| **@88chimes** | `88chimes/` | **3×/day** (`12:00, 16:00, 20:00`) | **22 ready** (`07–28`, through **Dec 23 12:00**) | **Buffer Free** (`07–16`, through **Dec 19 12:00**; top up `17–28` Dec 17–19) |
| **@the.same.street** | `samestreet/` | **2×/day** (`12:00, 18:00`) | **18 ready** (`10–27`, through **Dec 24 18:00**) | Through **Dec 24 18:00** |
| **@softspots3** | `softspots/` | **2×/day** (`12:00, 19:00`) | **26 ready** (through **Dec 28**) | Through **Dec 26 12:00** |
| **@the.endless.place** | `endlessplace/` | **2×/day** (`12:30, 18:30`) *(upgraded!)* | **7 ready** (`10–16`, through **Dec 19 12:30**) | Through Dec 22 (1×/day) |
| **@offbeat.zoo** | `offbeatzoo/` | **2×/day** (`13:00, 19:30`) | **0 ready** — waiting for `reels/01/` | None (skipped by user) |

### Attention Flag for Other Accounts
- **`@the.endless.place` (`endlessplace/`):** Upgraded from 1×/day to **2×/day (`12:30, 18:30 PT`)**, and remaining Reels `10–16` were shifted accordingly — it will now run out on **Dec 19 at 12:30 PT** (next empty slot: **Dec 19 18:30 PT**) instead of Dec 22.
- **Note on `reelpost wait` bug fixed during this upgrade:** Fixed `reelpost/cli.py` `_wait()` so an enabled account with an open slot and `0` ready Reels (like these 4 accounts before their first Reels are added) does **not** short-circuit `wait --up-to 330` for the other accounts that DO have Reels ready (covered by unit test `test_wait_ignores_open_slot_on_empty_account`).
- **Chrome state left clean:** Facebook was switched cleanly back to the personal profile after updating the `never.places` Page avatar; Instagram web is logged into `never.places` (never left on the personal account). The other session's `Google Flow - Animal Dance Lab` tab was never touched.
