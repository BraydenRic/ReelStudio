# Reel Studio (`BibleVerseDaily`) — Agent Rules

This **public** repo runs automated short-form social channels (Instagram, Facebook, TikTok, YouTube Shorts). **Never commit `.env`, tokens, or private account credentials.** Other bots push post records to `main`, so always `git pull --rebase` before pushing.

## Read First (Routing)

| Area | Doc |
|---|---|
| Active queue state & in-progress work | `HANDOFF.md` |
| Viral formula & 265-reel analytics playbook | `docs/analytics-viral-playbook.md` |
| Locked beat-cut templates (`main_22slot_v2`, `Memory Reboot`, `Subwoofer Lullaby`, `Snowfall`) | `docs/dreamcore-beat-templates.json`, `docs/retrofuturism-recipe.md` |
| Overnight V2 recipes (Glass ASMR, Rainy Lofts, 2D Cartoon, GPU Blender) | `docs/overnight-v2-recipes.md`, `docs/pixel-bro-playbook.md` |
| Blender Cinema & VFX breakdowns (`G4`→`L4` OptiX, V5 standards) | `docs/blender-cinema/README.md`, `docs/blender-cinema/08-shot01-v4-postmortem-and-v5-standards.md` |
| Shared zero-waste Colab GPU offloader (`colab-offload`) | `docs/colab-offload.md` |
| Google Flow workflow, limits & 0-credit backups | `docs/google-flow.md` |
| Posting engine (`facebook_page` + `instagram_login`) & new PC setup | `reelpost/README.md`, `docs/pc-setup.md` |

## Active Channels (Verified Live)

| Folder | Live Handle | Lane / Format | Schedule (PT) | Platforms / Auth |
|---|---|---|---|---|
| `softspots/` | `@softspots3` | Cozy "pick one" choice Reels | `12:00 / 19:00` | IG + FB + TikTok (`@soft.spots5`) + YT Shorts |
| `samestreet/` | `@the.same.street` | Uniform `u-style.jpg` dreamcore | `12:00 / 18:00` | IG + FB + TikTok |
| `endlessplace/` | `@the.endless.place` | Dreamcore worlds (`main` / `heavens`) | `12:30 / 18:30` | IG + FB + TikTok |
| `neverplaces/` | `@never.places` | Uniform `u-style.jpg` sunlit coastal waters | `11:00 / 17:00` | IG + FB |
| `pastthehill/` | `@past.the.hill` | Uniform `u-style.jpg` skyward meadows + Retrofuturism | `11:30 / 17:30` | IG (`instagram_login`) |
| `nearunreal/` | `@near.unreal` | Ultra-futuristic Year-2500 dreamcore | `10:00 / 16:00` | IG (`instagram_login`) |
| `unmadeframes/` | `@unmade.frames` | Zero-white prismatic retrofuturism | `13:30 / 19:30` | IG (`instagram_login`) |
| `88chimes/` | `@truelimitlab` | True Limit — 3D Human Body & Extreme Limits (rebranded 2026-12-31; paused pending Reel #1) | `12:00 / 20:00` | IG + FB + TikTok (`@truelimitlab`) + YT Shorts (`@truelimitlab`) |
| `feralfootwork/` | `@puresim.lab` | 2D Physics & 3D Scale/Math Sims (repurposed 2026-12-29) | `10:30 / 16:30` | IG (`instagram_login`) |
| `offbeatzoo/` | `@crisp.matter` | Satisfying Macro ASMR (renamed 2026-12-29) | `13:00 / 19:30` | IG (`instagram_login`) |
| `topcomment/` | `@youpromptit` | Autonomous daily "Top Comment" AI Reel | `12:00` (1×/day) | IG (`.github/workflows/topcomment.yml`) |

*(Legacy scripture posting under `accounts/` is disabled; keep `.github/workflows/refresh-token.yml` active so `IG_ACCESS_TOKEN_*` tokens stay fresh. Cloud cron dispatching runs via Vercel Schedules `reelstudio-scheduler` -> GitHub `workflow_dispatch` on `reels.yml` and `softspots.yml`.)*

## Non-Negotiable Production Invariants

1. **Pilot before scaling:** Never mass-generate untested batches. On any new template/format, stop after 1–2 image samples and get owner sign-off before spending video credits or batching. Match each Flow clip duration strictly to its template slot (+0.3–0.5s trim margin).
2. **Account & Meta safety:** Every Instagram account stays in its **own standalone Meta account** (never bundle into one Accounts Center or link to personal). Never bulk-delete posted grids or rebrand multiple accounts in one sitting. Keep Instagram research logged out.
3. **Max quality default:** Download Flow clips at **720p Original** (never Flow's wormy 1080p upscale), then interpolate (`RIFE v4.26`) and upscale locally to **`1440×2560`** (`Real-ESRGAN` in `~/rifeenv`, or `colab-offload` `SeedVR2` for hero cuts). Always preserve local GPU fallbacks alongside `colab-offload`.
4. **Locked creative recipes:**
   - **Uniform Dreamcore (`@the.same.street`, `@never.places`, `@past.the.hill`):** Attach `samestreet/brand/u-style.jpg` via `Search assets: u-style` on every `Nano Banana 3` prompt (`9:16`, smooth miniature-3D wording — never photorealistic, never indoor poolrooms).
   - **Beat cuts (`docs/dreamcore-beat-templates.json`):** Use `main_22slot_v2` (never the retired Dec 11 `7.448 / 11.105` cuts — blocked in `samestreet/build_beats.py`).
   - **Zero-White Retrofuturism (`@unmade.frames`):** Strictly zero white walls/tiles; animate free via `Veo 3.1 - Lite [Lower Priority]` (`0 cr`). If Flow shows an `"unusual activity"` notice, stop immediately and report — never retry/bypass.
   - **Indoor cozy scenes (`@softspots3`):** Never put snow/rain/blizzard words (even negated) in `Veo 3.1 - Lite` prompts — they leak as indoor speckles. Verify with `scripts/qa_full.py --check-indoor-specks`.
   - **ASMR audio (`@crisp.matter`):** Never run dynamic `loudnorm` on sparse ASMR (pumps silence & tail pops); use static linear `volume` + gentle `alimiter` and trim raw 6s Omni clips at `~5.2–5.3s`.
   - **`@88chimes` zero-bloat physics:** Zero shockwave torus hoops, zero spark/voronoi clutter, zero stacked HUDs, zero background music (pure event-only hits), and strict ball-inside-ring assertion every frame.
   - **Blender Cinema:** Never scale `TRELLIS.2` into hero focal megastructures (use CAD + 8K PBR); Cycles GPU tier is strictly `G4` -> `L4` (never `A100`/`H100` — zero RT cores; `T4` emergency fallback only, never silent downgrade); master theater audio via 64-bit zero-phase FFT EQ + Gaussian lookahead (`max_dx <= 0.08`, 0 clips).
5. **Mandatory `$0` full-motion QA before posting:** Watch + listen natively (Antigravity `read_file` `VideoOptions` at `6–24 FPS` + `audio`) AND run `~/rifeenv/bin/python scripts/qa_full.py <clip.mp4> --out /tmp/qa_out` (bursts + plumb-line X-ray + Synchformer). Clean up test files and temporary Downloads copies once staged or posted.
6. **Document repeatable wins & faults immediately:** When a recipe works or hits a fault, update the matching `PLAYBOOK.md`, `docs/`, or `HANDOFF.md` with dates and push.

## Checks

```bash
pytest reelpost                      # posting logic & schedule tests
~/rifeenv/bin/python scripts/qa_full.py <clip.mp4> --out /tmp/qa_out
```
