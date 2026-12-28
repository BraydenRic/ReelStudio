# 265-Reel Viral Analytics Findings & Unified Production Formula

**Analyzed:** 2026-12-28 (live Meta Graph API snapshot across 10 accounts, 265 Reels, exact `ffprobe` runtimes & completion ratios in `stats/dashboard-data.json`).

---

## 1. Account Tier Scorecard (Dec 28, 2026)

| Tier | Account | IG Followers | TT Followers | Total IG Views | Recent-6 Avg Views | Like Rate (Rec-6) | Avg Watch | Top Reel |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Tier 1** | **`@the.same.street`** | **148** | **78** | **53,006** | **1,600** | **11.5%** | `5.96s` | `#18` (`3,584`) |
| **Tier 1** | **`@past.the.hill`** | **40** | **20** | **8,035** | **815** *(surging)* | **10.0%** | `5.75s` | `#20` (`1,352`) |
| **Tier 1** | **`@offbeat.zoo`** (`@crisp.matter`) | **16** | `1` | **41,375** | **1,420** | `0.8%` | `6.87s` | `#09` (`20,398`) |
| **Tier 1** | **`@88chimes`** | `0` | `5` | **8,093** | **585** | `0.6%` | **`8.03s`** | `#33` (`1,687`) |
| **Tier 1** | **`@never.places`** | `12` | `5` | **6,456** | **381** | **7.5%** | `4.56s` | `#28` (`1,605`) |
| Tier 2 | `@softspots3` | `5` | `1` | `5,788` | `142` | `5.8%` | `7.44s` | `#19` (`168`) |
| Tier 2 | `@the.endless.place` | `7` | `50` | `4,249` | `122` | `9.0%` | `4.31s` | `#19` (`149`) |
| Tier 2 | `@near.unreal` | `3` | — | `2,450` | `139` | `6.1%` | `4.68s` | `#16` (`221`) |
| Tier 2 | `@unmade.frames` | `6` | — | `1,824` | `96` | `4.6%` | `4.36s` | `#03` (`146`) |

---

## 2. The Two-Gate Instagram Algorithm Formula (Proven by Our Data)

### Gate 1 — Escaping 150-View Jail → 1,500+ Floor = **Completion % + Rewatches (`views/reach`)**
- **`@offbeat.zoo` (`n=18`):** `corr(views, completion) = +0.672`, `corr(views, views/reach) = +0.650`, `corr(views, avg_watch_sec) = +0.602`.
  - **Critical Runtime Catch:** The `20,398`-view breakout **`#09`** was **`17.5s`** (`10.02s` watch = **`57.3%` completion**, `1.28×` rewatches). Stretching later pours (`#11, #13, #15–#17`) to **`23.1s`** kept watch time at `7.2–8.9s` — **crashing completion from `57.3%` → `31–38%`** and rewatches from `1.28×` → `1.13×`, capping every single one at `1,300–1,790` views!
  - Reverting to old wood-table glass fruit cutting (`#18–#20`) dropped watch time to `5.8s` (`37%` completion, `0` shares, `0.6–1.3%` likes).
- **`@past.the.hill` (`n=24`) & `@never.places` (`n=33`):** Every Reel above `1,000` views achieved **`50–68%` completion (`7.5–9.8s` watch)** and **`1.22–1.30×` rewatches**. Reels longer than `16s` or under `30%` completion died at `~122` views.
- **`@88chimes` (`n=35`):** `corr(views, avg_watch_sec) = +0.517`. High watch time (`12.5–14.5s` on `#33: 1,687` & `#35: 1,357`) came strictly from **unfinished physical suspense** (*"100 marbles, only 1 survives"*), while passive `"guess the song"` scored `1.5–4.1s` watch and died at `33–106` views.

### Gate 2 — Breaking 1,500-View Jail → True Breakout = **Shares/Reach + Saves + Uncanny Visual Novelty**
- **`@the.same.street` (`n=33`):** **`share_rate` (`r = +0.425`)** and **`save_rate` (`r = +0.320`)** are the #1 and #2 strongest predictors of views.
  - **Top Winners (`2,011–3,584` views, `17–58` shares each):** Every single winner puts **one unforgettable surreal/uncanny twist repeated down the entire street**:
    - `#18` *"one lantern for every house"* (`3,584` views, `18` sh, `31` sv)
    - `#20` *"the moon here is wrong"* (`2,534` views, **`31` sh**, `26` sv, `13.6%` LR)
    - `#23` *"every garden, one colour"* (`2,290` views, **`58` sh = `3.19%`!**)
    - `#14` *"every house got the same balloon"* (`2,220` views, **`12.62s` watch = `87.0%` completion!**)
    - `#29` *"cloud laundry day on the same street"* (`2,160` views, `12.05%` LR)
    - `#17` *"don't stay here after dark"* (`2,011` views, `14.58%` LR, `19` sh, `20` sv)
  - **Weaker (`184–1,121` views, `0–6` shares):** Generic cozy/seasonal scenes (*"christmas"*, *"feels like a memory"*).
  - **Format Mix:** Animated (`1,709` avg, `43.4%` comp) + Beat-Cut (`1,483` avg, `11.6%` LR, `0.74%` SR, **`0` Flow credits**) — keep alternating Noon Animated / 6 PM Beat-Cut, upgrading both with bold surreal visual motifs.
- **`@past.the.hill` (`n=24`):** **`share_rate` (`r = +0.598`)** and **`like_rate` (`r = +0.534`)** drive every breakout (`#20: 1,352`, `#22` *"the pink skyway we were promised"* `1,347` / `67.4%` comp / `13.0%` LR / `9` shares, `#21: 1,245` / `13.1%` LR).

---

## 3. Permanent Production Rules (Locked by Owner 2026-12-28)

1. **100% Clean Frame (ZERO Text / Corner Tags / HUD Clutter):** Owner explicitly requires ultra-clean, zero-text visuals on ASMR and Dreamcore Reels. Never add `"1 / 2 / 3"` corner tags or overlay text.
2. **Tight Runtime Ceiling (`10–14.5s` MAX — NEVER `21–23s`!):**
   - `@offbeat.zoo` ASMR: target **`10–13s` total** (`2× 5.0–5.5s` or `3× 4.0–4.3s` tight high-impact payoffs) so an `8–10s` average watch produces **`65–90%` completion + automatic loop rewatches (`1.30×+`)**.
   - `@the.same.street` & `@past.the.hill`: strictly **`14.5s`** native-speed (`main.m4a`, `4× 4s` clips at `1.0×` or `22`-image beat-cuts). Never exceed `15s`.
3. **Instant `t = 0.0s` Mid-Action / Unfinished Tension Hook:** Start `<0.3s` before physical contact, movement, or transformation so viewers are immediately locked into seeing the climax (zero dead setup frames).
4. **High-Novelty Shareable Payoffs:**
   - **Dreamcore (`samestreet` / `pastthehill`):** Every Reel must feature ONE unmistakable uncanny/surreal/monochrome/impossible-architecture visual hook — never generic pretty streets or generic clouds.
   - **ASMR (`offbeatzoo` / `@crisp.matter`):** Retire wood-table glass-fruit cutting, slow-mo glass spheres, zero-tolerance EDM fits, hot-wire slices, and repetitive 23s abstract pours. Scale clean matte-black obsidian studio concepts with unmistakable **tension → visceral real-time climax** (Cryogenic Liquid Nitrogen Thermal Shock, Real-Time Hydraulic Press vs. Fragile Blown-Glass Honeycombs/Lattices, Tight `9.5–12.5s` Obsidian Molten Metal Pours).
5. **Color Palette Rule (Owner Feedback + Live Data Audit 2026-12-28):**
   - **`@the.same.street` (`n=33`):** Warm/balanced frames (`<30%` heavy blue) average **`1,753` views** vs **`1,469`** for heavy-blue (`>=30%`), `corr(views, warmth) = +0.178`. All Top 6 winners (`#18, #20, #23, #14, #29, #17`: `2,011–3,584` views) sit at `0%–32%` blue.
   - **`@past.the.hill` (`n=16`):** Warm pastel/golden-hour hits (`#22` pink skyway `1,347` at `2%` blue, `#21` `1,245` at `10.6%` blue) outperform heavy-blue (`>=30%`: `393` avg vs `<30%`: `434` avg; the bluest Reel `#02` at `69.2%` blue sank to `131` views).
   - **`@never.places` (`n=23`):** Bright turquoise water paired with crisp white/cloud/pastel contrast (`#28` `1,605` at `53%` blue) beats dark indoor/orange misses, but crossing `>=60%` wall-to-wall blue (`#25` `75%` → `258`, `#30` `58%` → `141`) drops views back to ~210 avg.
   - **Rule:** Never drown Reels in wall-to-wall deep blue; always balance water/sky with crisp warm-white, coral-pink, golden-hour, pastel-peach, or lush-green contrast.
6. **Molten Metal Pour Empty-Mold Rule (`@offbeat.zoo`, Owner QA Catch 2026-12-28):** Frame 0 MUST start with **100% empty dry matte-black obsidian grooves** so the pour visibly fills the channels from empty → full (never pre-filled molds where pouring doesn't increase fill volume).
6. **Facebook Page Reels Audit Note (2026-12-28):** Synced all 5 FB Pages (`stats/facebook-reels.json`): `179` FB Reels had `2` total plays because the Meta Developer App is in Development Mode (making all FB Reel URLs `"This content isn't available"` to logged-out users while IG remains public). Owner chose to leave FB parked for now and focus 100% on IG + TikTok winners.
