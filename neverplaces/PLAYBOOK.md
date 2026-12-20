# never.places playbook (@never.places)

> **✅ 2026-12-16 STATUS — FALSE-POSITIVE HIJACK LOCK RESOLVED & BACK ONLINE:** After the Dec 15 night rebrand + 172-Reel bulk delete across 4 accounts, Meta's automated compromise/hijack detector split all 9 profiles into separate standalone Meta accounts and placed a 30-day messaging restriction (*"prohibited commercial practices"*) on `@never.places` (spilled to the personal account). Owner unlocked `@never.places` (now in its own standalone Meta account — **never re-link**), completed ID verification, and Meta **lifted the restriction ~30 minutes later (`~14:52 PT`)**; the `www.facebook.com` checkpoint was cleared (`~15:01 PT`), `NEVERPLACES_FB_PAGE_TOKEN` (`Never Places` ↔ `@never.places`, expires `never`) was refreshed, pushed to GitHub Secrets, and verified live (`15:35 PT`), and `reels.yml` / `softspots.yml` were **re-enabled (`15:37 PT`)**.

> **REBRAND (2026-12-15 night — see `REBRAND_HANDOFF.md` for full cross-account details):**
> Pivoted out of the flat multi-theme rotation (`9` posts, median `118` views, `0` shares) into a
> razor-focused **Sunlit Liminal Waters & Glass Horizons Dreamcore** lane (inspired by
> `@the.same.street`'s proven high-def bright-sky daylight formula, without duplicating suburban
> streets).
> - **Handle kept:** `@never.places` (`never places`) so the existing Facebook Page & TikTok stay
>   intact with zero Meta Page-rename rejection.
> - **Visual refresh LIVE (IG + FB Page):** New 1080×1080 avatar (`neverplaces/brand/profile.jpg` —
>   solitary white archway standing in crystal turquoise shallow water under bright cerulean sky and
>   sculpted cumulus clouds), new IG bio (`places you almost remember 🌊`), and all 9 old mixed-theme
>   IG Reels cleared.
> - **Queue & schedule:** Upgraded to **2×/day (`11:00, 17:00 PT`)**. The 7 old mixed-theme queued
>   folders (`10–16`) were moved cleanly to `neverplaces/pre_rebrand_queue/` so no off-brand posts
>   fire. Start new sunlit liminal-waters Reels at `neverplaces/reels/10/`.

## Approved Style Formula (LOCKED 2026-12-16 — Owner: *"Yes, this is it! Amazing!"*)
- **EXACT SAME smooth miniature-3D uniform dreamcore style as `@the.same.street`**, differentiated via **water / coastal mega-scale uniform buildings & structures** (e.g., hundreds of slender pastel house-skyscrapers rising in dead-straight grids out of calm turquoise sea, pastel stilt-house boardwalks over mirror-still turquoise water, floating pastel house islands & bridges — **NEVER indoor tiled poolrooms**, NEVER realistic resorts, NEVER non-`main` songs!).
- **Flow settings (`0 cr` images):** `Nano Banana 3 · 9:16 · 2K · High · x2`, **`samestreet/brand/u-style.jpg` attached via `Search assets: u-style` on EVERY prompt**.
- **Exact prompt header:** `Uncanny dreamcore landscape, vertical 9:16. Everything is too perfect, too clean and too uniform, like a place from a dream. Smooth and soft, very slightly stylised like a pristine 3D render or a miniature model, with a tiny bit of fine leaf texture in the trees and grass, sharp and clean, no grain, no haze, no people, no text. Lighting: calm bright turquoise shallow water stretching to the horizon, a vivid deep blue sky with a few smooth round cartoon-soft white clouds, crisp even midday light, soft clean shadows, saturated colours. Scene: <creative water/coastal uniform building concept>. Use the reference image ONLY for its visual style (rendering, smoothness, texture, colour saturation). Do NOT copy its composition, its street or its time of day: follow the scene and the lighting described here, with a completely new camera position.`
- **Audio:** Always `endlessplace/sounds/main.m4a` (`[3.622, 7.245, 10.879]`, `14.5s` animated; exact 21 melody cuts for 22-image beat-cuts).

## Production Pipeline & Approved Queued Lineup (`11–15`, 2026-12-16 Evening — Owner Approved ALL 5!)
- **Flow project (`/u/5/`, see `HANDOFF.private.md`):** `Past The Hill` (`d3e762b0-b968-42c2-96d5-465c87e305fb`, shared `u-style.jpg` asset library) / `Never Places Waters` (`a0422976-9f67-4982-9a91-67f00c869348`)
- **Approved Max-Quality Pipeline (`1440×2560 @ 30fps`, native real-time speed):**
  1. **Images (`0 cr`):** `Nano Banana 3 · 9:16 · 2K · High · x2` (`1530×2720`) with `samestreet/brand/u-style.jpg` attached via `Search assets: u-style` on EVERY prompt + exact `week1` miniature-3D header + water/coastal mega-scale pastel buildings/structures (NEVER indoor tiled poolrooms). Always show owner all stills before animating.
  2. **Video (`12 cr`/shot = `48 cr`/Reel):** `Omni 1.2 Flash · 9:16 · 720p · 4s · x1` (`3.92s` native duration → **`stretch x1.00`**, zero slow-mo morphing artifacts!). Visually QA every clip start/mid/end before assembling.
  3. **Assembly:** Local GPU `architecture/build_tour.py` (Real-ESRGAN `1440×2560` + `endlessplace/sounds/main.m4a`, `song_start: 0.012`, `cuts: [3.622, 7.245, 10.879]`, `song_end: 14.5`).
- **Posted (`10`, kept live per 2026-12-16 Meta anti-hijack rule) & Approved Queue (`11–15`, Dec 16–18 PT):**

| # | Slot (PT) | Format | Sound | Hook / Theme (`u-style.jpg` Creative Ocean Dreamcore) |
|---|---|---|---|---|
| 10 | Dec 16 11:00 | 4-shot Animated | Lagoon (`12.0s`) | *(POSTED LIVE — kept up)* `would you walk through it? 🌊` |
| 11 | Dec 16 17:00 | 4-shot 4s Native | `main.m4a` (`14.5s`) | **N1:** `would you live out here in the sea? 🌊🏠` (pastel house-skyscrapers rising from turquoise sea, stilt boardwalks, floating lawn-islands & ocean pyramid) |
| 12 | Dec 17 11:00 | 4-shot 4s Native | `main.m4a` (`14.5s`) | **N2:** `places you only see in dreams 🌊☁️` (concentric floating pastel house-rings, sea-bridge to clouds, spiral ocean house-tower & calm turquoise grid) |
| 13 | Dec 17 17:00 | 4-shot 4s Native | `main.m4a` (`14.5s`) | **N3:** `sunset on a sea that doesn't exist 🌅🌊` (pink-orange sunset mirror ocean with glowing pastel house towers, piers & floating lawn-islands) |
| 14 | Dec 18 11:00 | 4-shot 10s→3.6s Native | `main.m4a` (`14.5s`) | **N4:** `when the ocean glows at 3am 🌙🌊` (deep starry moonlit sea with glowing-window pastel house-skyscrapers, piers & ocean rings) |
| 15 | Dec 18 17:00 | 4-shot 10s→3.6s Native | `main.m4a` (`14.5s`) | **N5:** `pick one ocean world to stay in forever ☁️🌊` (waterfall pastel house island, sakura canal village, pastel coastal spiral & cloud-ring lighthouse town) |

The multi-theme account (historical notes below): one account, several distinct styles in rotation
(the user's call, 2026-12-07: "a number of different themes, not as specific"
as The Endless Place). Style formulas and the reference research live in
**`docs/style-library.md`**; this file holds the account's own status and
decisions. **Update it whenever something is learned or decided.**

## Decided

- 2026-12-07: name **never.places** (user). Path there the same night:
  dreamt.places → nowhere.visions → Instagram sign-up refused nowhere.visions
  → never.places. No "AI" in the name: Instagram's
  AI label and TikTok's AI-content switch disclose it.
- TikTok AI-content label on for every upload (the user's rule since
  2026-12-07 for The Endless Place, applied here from the start).
- Songs get built into the video file when the API can't attach them.
- 2026-12-07 (later): **the whole account goes Sideways** (user): every Reel
  is made 16:9 and rotated into the 1080x1920 file, opened by the intro card
  (`neverplaces/intro.py`). A Flow 1080p upscale of a 16:9 clip is exactly
  1920x1080, so it fills the rotated frame at full quality.
- **Reel 01 = the walker beat switch on Sleeping city (Aura Version)**, his
  outfit changing with every world (user, 2026-12-07). Images first and
  perfect; then video tests straight at **720p** (user: no 360p tests, so a
  test that works is usable). The intro cards should end on the song's first
  bass hit (~5.2 s).
- First walker batch for Reel 01 (6 new worlds, 9:16, before the sideways
  decision) showed: the path line drifts in height between worlds (must be
  locked), "jungle temple" came out as a gothic castle (too close to the
  knight world), one clockwork image put him on an upper platform.
- **Sideways (16:9) walker worlds, 2026-12-07:** master made text-only (first
  try came out with him ~1/5 of the frame height despite "one tenth"; a free
  edit "only make the knight much smaller: one third of his current size"
  fixed it), renamed `walker-169-ref` in Flow, then 11 worlds × 4 with the ref
  attached. Result: path surface at ~70% height and the man centered at the
  same size in nearly every image (checked with crops around the center
  line). Fails: the log path in the mushroom world sat higher (fix: "flat
  stone bridge … exactly the same height as the reference's path … never
  higher"), the wizard came out as an old bearded Gandalf look (fix: "the same
  young man as in the reference, clean-shaven, no beard", hooded cloak
  instead of a pointed hat), and 2 of 44 had him off to the right. Prompts:
  `reels/01/prompts.json`; master 2K copy: `reels/01/worlds/01-knight-castle.jpg`.
- **How the reference cuts this song (measured 2026-12-07):** @pazgtmc's
  Reel DglnfANBUi1 (Sleeping city Aura, its audio starts 0.24 s before our
  `sleeping-city-aura.m4a`): intro until the first big hit, then a switch
  **every 8 beats (~2.87 s), steady to the end**; it does not speed up in
  the double-time part. Cuts in song time: 5.06, 8.03, 10.93, 13.83, 16.63,
  19.53, 22.33, 25.13, end ~27.4 → **8 scenes after the intro**. So Reel 01
  needs 8 worlds (8 clips × 12 credits ≈ 96), not 11. User (2026-12-07):
  "it doesn't need to be every single hit".
- **Reel 01 plan (user, 2026-12-07): intro cards + 6 worlds ≈ 22.3 s**
  (cuts at song 5.1, 8.0, 10.9, 13.8, 16.6, 19.5, end 22.3; ~72 credits):
  Mars, underwater, desert statue, cyberpunk, crystal cave, cloud palace.
  Knight castle, jungle pyramid, clockwork, viking aurora, cherry torii,
  mushroom forest are kept for Reel 02 "if it works good". Length reasoning:
  reference top Reels run 11–24 s; voidseasonart's 17.2M sideways Reel is
  23–24 s.
- Video test (2026-12-07): Mars as the start frame (uploaded 2K file),
  Video · Frames · Omni 1.2 Flash · 16:9 · 720p · 4 s · x1 = 12 credits
  (Flow had carried over Ingredients and x4 = 48 credits; fixed before
  Enter). Motion prompt: sideways tracking shot keeping him centered.
  **Result: it works.** Measured on the 1080p upscale (24 fps, 3.92 s): the
  walker stays at 49–53% of the frame width the whole clip, the legs cycle
  naturally, and the scene slides left with parallax (ledge ~8 px, middle
  ~2 px, far cliffs ~1 px per 0.25 s at 480 px wide), i.e. a real tracking
  shot, not a moonwalk. Prompt: "Smooth sideways tracking shot: the camera
  glides steadily to the right at exactly walking pace, keeping the tiny
  astronaut in the exact horizontal center of the frame the whole time as he
  walks left to right along the flat rock ledge with a steady, natural,
  unhurried stride. [world details slide past with gentle parallax] The
  camera's height and level stay fixed: no zoom, no tilt, no shake, no cuts.
  The rock stays completely rigid with no bending or warping. Epic, calm,
  dreamlike. No text, no watermarks." Clip: `reels/01/clips/02-mars.mp4`.
  Check tool: scratch `motion.py` idea = horizontal cross-correlation per
  band + bright-blob x of the walker.
- **Intro v5 (2026-12-07):** the user found v4 "looks like 360p" and asked
  for the clean look of the account "with AI in its name" (@agiaayush.arts).
  Measured its 2.7M-view Reel DgEVYjcv8WQ: the file is **1440x2560**; the
  whole intro is drawn sideways (reads on a turned phone): bold extended gold
  "Rotate Your Phone" / "For Better Experience", a glossy phone with a gold
  rim and a light glint sweeping its screen, curved gold arrows, then a white
  "USE HEADPHONES FOR THE BEST EXPERIENCE" card with a solid headphones
  icon, crossfading into the first scene (~7.5 s; ours fits 5.06 s, ending
  on Sleeping city's first hit). `neverplaces/intro.py` v5 rebuilds that
  look in our own drawing: Orbitron Bold + Lato Bold (OFL, in
  `neverplaces/fonts/`), 2560x1440 layout rotated clockwise into 1440x2560,
  CRF 12. Reels are now assembled at **1440x2560** (Flow 1080p clips scaled
  to 2560x1440 with lanczos, then rotated).
- **Intro v6 (user, 2026-12-07: "make it cleaner"):** card 1's words must
  read on a phone held normally (upright card), the headphones card stays
  sideways; and a clean green animation (seen on another account; the user then clarified it is a **check**, not a reverse/refresh arrow: a green ring draws itself, then a checkmark inside)
  on the phone's screen when the turn lands
  before the glint. User: "not bad at all" but came in too fast → now
  unhurried: phone turns 0.7–1.35 s, ring draws 1.45–1.95 s, check
  1.95–2.3 s, springy pop + glow pulse + faint green wash on the screen,
  glint 2.5–3.1 s, card 1 ends 3.3 s, headphones 3.4–5.06 s.
  **APPROVED (user, 2026-12-07): "extremely clean good job".** Render:
  `brand/intro-approved-5.06s.mp4`; design details in `docs/style-library.md`.
- **Stitch test (2026-12-07):** Mars + underwater (`clips/03-underwater.mp4`,
  start frame = Flow tile "Man in diving suit walking" without the air
  hose, `worlds/03-underwater.jpg`; same tracking prompt with the world's
  details; 12 credits, ~261 left after both). **Cut times = the song's deep
  bass onsets** (steepest rise of the <150 Hz envelope in
  `sleeping-city-aura.m4a`): 5.215, 8.12, 11.00, 13.875, 16.755, 19.61,
  22.465 s (pazgtmc's cuts sit ~0.1 s earlier; we follow the Endless Place
  rule that was approved as "perfectly timed"). Snapped to 30 fps frames:
  intro 156 frames (render `intro.py out 5.2`), Mars 88, underwater 86.
  **Stride match:** each 3.92 s clip is longer than its 2.9 s section, so
  pick where it starts: leg close-ups (crop 120x80 at x 900, y 705 of the
  1080p clip, every frame) → cut where the legs pass each other in both
  clips: Mars ends at clip 3.44 s (starts 0.507), underwater starts 0.27 s.
  Assembly: each clip trim → fps=30 → frame count → scale 2560x1440
  lanczos → transpose=1, concat after the intro, audio 0–end, CRF 14.
  Test file sent to the user: `Downloads/never-places-test-stitch.mp4`.
- **Clip length (user, 2026-12-07: "are we wasting seconds?"):** Flow's
  Length goes down to **3 s (9 credits)**; Mars and underwater were made at
  4 s (12) and only ~2.9 s of each is used. The remaining sections are
  2.86–2.88 s, so the rest are made at **3 s** (~2.92 s long). Trade-off: no
  room to slide the clip for a stride match (match pace/position with a
  small speed change instead). The user also noticed the diver walks a
  "tiny tiny" bit slower than the astronaut: even it out with setpts in the
  final cut (free).
- **Reel 01 assembled (2026-12-07):** clips 04–07 made at 3 s (9 credits
  each; ~225 credits left). Build: `python -m neverplaces.build_walker
  neverplaces/reels/01` reads `reels/01/edit.json` (song, cut times,
  per-section clip/start/speed), renders the intro to end exactly on the
  first cut, scales each clip to 2560x1440, turns it clockwise and writes
  `reels/01/reel.mp4` (1440x2560, 22.47 s, 674 frames). Walking pace was
  evened out from a leg-motion stride measurement (period in frames at
  24 fps: mars 15, underwater 18, desert ~18, cyberpunk 16, crystal 17,
  cloud 15) with speed 0.91–1.06. Sent to the user as
  `Downloads/never-places-reel-01.mp4`. **User: "Extremely clean good job"
  (2026-12-07).** Then timed on all 4 kept song versions (Aura, Speed Up,
  Slowed, piano) with `beatgrid.py` + `edit-*.json`; every cut within 25 ms
  of its bass hit. **The full recipe, timings and pitfalls: `WALKER.md`.**
- User on the 4 versions (2026-12-07): Aura, Speed Up, Piano "perfect";
  Slowed "completely off" → its grid was half a bar off; fixed by mapping
  the approved Speed Up cuts across (same recording x0.795). Exports now
  capped at 22 Mbps for Instagram's 25 Mbps limit (were peaking at 34.5).
- Slowed's second grid was "still way off" (user; one last chance before
  dropping it): ~0.2 s late because the bass swells. Third grid copied from
  a real edit on the Slowed audio page (Df-FeSqM9AJ), within 10 ms of it.
  **User: "3 is good now" (2026-12-07): all four versions approved.**
  Details in WALKER.md.
- Chrome on this PC blocks repeated script downloads from Flow (2nd canvas
  download never arrived) and a fetch from flow.google.com to localhost
  hangs (local network access not granted). Showing a canvas overlay in the
  Flow tab works for review (the user sees it too).

## Taste notes (user)
- 2026-12-08: **really likes the Japanese aesthetic** (Reel 05's cherry-blossom
  lantern canal at dusk): bring it into more Reels and worlds.
- 2026-12-08: doesn't like single-shot "impossible object" Reels (sky whales).

## Direction (user, 2026-12-08): explore "sendable" Reels seriously

Reels people forward to someone (couples, best friends, family) are the
top direction to explore across many themes; Reel 06 (snowman's journey to
Mrs. Snow) is the first. Rules + idea bank: `docs/style-library.md` →
"STRATEGY: make Reels people SEND to someone".

## Status

- **2026-12-11: never.places is full through Dec 22 on all three platforms,
  all in true 1080p.** 12/14/16 uniform dreamcore (fully animated, Endless
  "main" song) queued Dec 18/20/22 noon with covers (first frame of clip 1)
  after the user's OK. The user then found the Reels soft ("other people's
  reels look like 4K"): every clip so far had been the 720p original. Fix:
  re-downloaded all 42 clips (12 dreamcore + 30 tour) as Flow's free
  **1080p Upscaled**, one clip per page with a 45 s wait (method:
  `endlessplace/PLAYBOOK.md` → uniform dreamcore), and rebuilt 09-16 with
  identical timing. 41 of 42 came through; villa clip 6 (pool deck) came
  back 720p on three tries, so it was upscaled locally (lanczos + unsharp).
  Some 1080p requests return the 720p file (no `_1080p` in the name);
  retrying that clip alone usually works.
  **Replacing a scheduled TikTok** (user approved, 2026-12-11): TikTok has
  no "replace video", so upload the new version for the same date first,
  then delete the old one: in Posts, the row's last button (the "…"
  actions) → Delete → "Delete post?" → Delete. Find the row by its video
  id (`a[href*="/video/<id>"]`), since both copies share the caption.
  Write down the old ids before uploading.
- **2026-12-10 (user approved by voice): tours queued Dec 16 (10 cliff
  house), Dec 17 (11 sleeper train), Dec 19 (13 redwood treehouse), Dec 21
  (15 fjord yacht)**, all on snowfall's house-tour cuts, noon, with covers.
  Dec 18 / 20 / 22 (12, 14, 16) are kept for three **uniform-dreamcore**
  Reels (user: "prove that we can make videos that are good in this style"),
  so the tours aren't back to back. **TikTok: all four scheduled the same
  day** (cover, AI label, both checks clear, each once in the content list).
  Fault: the first upload of 10 sat on "Content check lite: Checking in
  progress … about 10 minutes" for 25+ minutes (not the daily-limit
  message); Discard → fresh upload cleared both checks in 25 s.
  Uniform-dreamcore images for 12/14/16 are in their folders; waiting for
  the user's OK before video (song: The Endless Place "main", 4 shots of
  3.62 s → 4 s clips, 12 credits each).
- **2026-12-10: Reel 09 "would you live here? 💧" = the first house tour**
  (moody jungle waterfall villa, 6 rooms, still camera, "snowfall"),
  approved and scheduled by the user for **Tue Dec 15 12:00** (post.json +
  cover). New proven template: `styles/house-tour.md`. Next empty day:
  **Dec 16** (Reels 10–16 for Dec 16–22).
  TikTok scheduled in Studio the same day (Dec 15 12:00 PM, cover, AI
  label on, both checks clear, confirmed once in the content list).
  **Chrome's TikTok is now never.places.** Switching accounts: open
  `tiktok.com/logout` (logs out directly), then "Continue with Google" and
  click the account row with `eval` on `[data-identifier=…]`. never.places
  uses **its own Google account** (the user's, kept out of this public repo;
  ask if unsure). The.endless.place uses the user's personal Google account.
  The chooser lists 8 Google accounts and signing in with the wrong one
  logs into (or creates) a different TikTok, so never guess.
- **2026-12-09 (user): fill never.places and The Endless Place through
  Tue Dec 22, the day Soft Spots' queue ends** (Soft Spots needs nothing
  extra). never.places = Reels 08–16 (Dec 14–22), The Endless Place = Reels
  11–16 (Dec 17–22). Make several at once.
- **New templates (user, 2026-12-09):** (1) **"Two Different Worlds"**
  (song 25): two characters, each alone in their own world, meet on the
  song's drop; first one = the Tanabata lovers (Japanese) →
  `styles/two-worlds.md`. (2) **A never.places Reel on The Endless Place's
  song** (anotherworldcore "main"), "more unique, more like
  @dreamcode_films" → `styles/dream-flight.md`. Rejected: "friends through
  the seasons" on "7 Weeks & 3 Days" (user: "we are pushing a bit too hard
  into the sending-Reels genre") and the Polar Express train.
- **Tanabata on "Two Different Worlds" dropped** (user, 2026-12-09: "doesn't
  make much sense, the song doesn't fit the vibe") → `experiments/08-tanabata/`;
  Reel 08 still open. Details: `styles/two-worlds.md`.
- **Balance (user, 2026-12-09):** sendable Reels are one strand, not the
  whole account; mix them with pure-spectacle ones.
- **Look rule (user, 2026-12-09):** the land-curled-overhead vortex (top of
  the frame mirrors the bottom) is for dream flight only; default to one
  believable world with a normal horizon (`docs/style-library.md`).
- **Dream flight shelved too** (user, 2026-12-09, after v7: "honestly this
  is just a mid reel … maybe just go next") → `experiments/08-dream-flight/`,
  Reel 09's dreamcode images → `experiments/09-dreamcode-images/`; lessons
  in `styles/dream-flight.md` → Status. **Reel 08 (Mon Dec 14) still open:
  next one goes on a proven template.**

- **End of 2026-12-09 (second PC):** queue 04 Thu Dec 10 (trip walker) →
  05 Fri Dec 11 (Snowman) → 06 Sat Dec 12 (Runaway) → **07 Sun Dec 13
  (long-distance otters, on the Snowman template)**, all three platforms.
  **Next empty day: Mon Dec 14** (Reel 08). Credits on the Ultra account:
  about 9,800 − 18 (Runaway) − 162 (otters) ≈ 9,620; check the account menu.
- Rule learned today: **a template = the same song + the same cuts** (only
  the clips change); a new song = a new template, only when the user asks.

- **2026-12-09: Runaway worlds approved and scheduled as Reel 06, Sat Dec 12
  12:00** (IG/FB via reelpost, TikTok in Studio with cover + AI label, both
  checks clear). **Snowman's journey is now folder 05** (Fri Dec 11), so the
  folder order matches the dates. Runaway is a proven template (recipe at
  the top of `styles/runaway-worlds.md`). Queue: 04 Dec 10, 05 Dec 11, 06
  Dec 12; **next empty day Sun Dec 13** (Reel 07: a "sendable" story idea).

- **Posting time is noon Pacific on Instagram/Facebook from Dec 9** (user,
  2026-12-08; was 17:00). Reel 02 went up late on Dec 8 (17:40) because GitHub
  skipped its scheduled runs; fixed in `reelpost/README.md`. TikTok keeps
  17:00 for the Reels already scheduled in Studio.

- **Reels 05–07 built 2026-12-08 night, waiting for the user's OK** (user:
  make three in parallel without check-ins, images first to save credits):
  05 "Runaway worlds" (sideways, AURORA "Runaway", `styles/runaway-worlds.md`),
  06 "Snowman's journey" (upright story, slowed "Snowman",
  `styles/snowman-journey.md`), 07 "Sky whales" (one shot, predmet "Peace",
  `styles/sky-whales.md`). Each folder has `preview.mp4` (not `reel.mp4`
  until approved), cover, caption. Proposed: Fri Dec 11, Sat 12, Sun 13 at
  noon. Made on the Ultra account (credits 10,050 → 9,845). The dropped
  snow-globe Reel lives in `experiments/05-snowglobe/`.
  **Later the same night:** 05 v2 (timing fixed: cuts only on audible hits),
  06 v2 (extra cut at 11.20; the user: "could be so fire", started the
  "sendable Reels" direction), **07 sky whales dropped** ("very mid") →
  `experiments/07-sky-whales/`; Reel 07 needs a new idea (a sendable story).
- **Reel 04 = "how was your trip?" trip walker, approved 2026-12-08** (v6:
  portal intro, 13 worlds/outfits on every big beat of song 24, depth
  parallax). **Scheduled Thu Dec 10, 12:00 Pacific on all three**:
  `reels/04/reel.mp4` + `post.json` hold, cover = her smiling with the
  passport, TikTok scheduled in Studio (Dec 10 12:00 PM, AI label on, both
  checks "No issues found"). **It's now a proven template:** the exact
  recipe to make the next one is at the top of `styles/trip-walker.md`
  (~117 credits each). To do on Dec 9 after Reel 03 posts: `gh workflow run
  reels.yml -f mode=check -f account=neverplaces` (04 is then next) and add
  03's TikTok link to `state.json`.

- **Reel 03 = infinite zoom loop, approved 2026-12-08** (upright, no intro
  card, Polar Express main title, beat-synced; recipe
  `styles/infinite-zoom.md`). **Scheduled for Wed Dec 9, 17:00 Pacific on
  all three** (user, 2026-12-08): video committed, `reels/03/post.json`
  holds it until then; TikTok scheduled in Studio (Dec 9 5:00 PM, AI label
  on, cover uploaded, music copyright check "No issues found" even with the
  Polar Express theme; sound shows as "Original sound - never places"). To do after Reel 02
  posts on Dec 8: `gh workflow run reels.yml -f mode=check -f
  account=neverplaces` (03 is then the next Reel) to confirm Instagram
  accepts it.

- **Reel 02 SCHEDULED for Tue Dec 8, 17:00 Pacific** (user approved
  2026-12-07 late; music swell from −32 dB). TikTok: scheduled in TikTok
  Studio for Dec 8 5:00 PM with the tree cover and the AI label on (both
  checks "No issues found"). Instagram + Facebook: `account.json`
  `"enabled": true` (5 pm daily from now on) and `reels/02/post.json`
  holds it until Dec 8 17:00; a `mode=check` run passed ("Instagram
  accepted the video", 14.9 MB, cover_url set). GitHub's timer can make
  Instagram/Facebook a few hours late. Record the TikTok link in
  `state.json` after it goes up.
- Reel 02 details:
  six hyperreal Christmas worlds (train → carousel → chandelier avenue →
  giant snowman → giant tree → snow-globe reveal) on song 02, the
  Christmas bells sound, cut every ~1.03 s (copied from rank.sss).
  `reels/02/reel.mp4` (10.8 s, 1440x2560), cover = the tree
  (`reels/02/cover.jpg`), caption draft in `reels/02/caption.txt`. 54
  credits, all six clips first try. Full recipe + faults:
  `styles/winter-worlds.md`.

- **Proposed Reel plan (2026-12-07, waiting for the user):** one new style
  per Reel, each on a song from the set (`sounds/README.md`):
  02 Snowman (12/13/15) × dark cozy winter worlds, slow camera, cut on the
  beats (December now); 03 7 Weeks & 3 Days × walker beat switch #2 (the 6
  saved worlds); 04 predmet "Peace" (11 s) × one impossible object, single
  shot; 05 rank.sss (12 s) × immersive lush world, slow look-around; 06
  Airplane Mode × sky/flight worlds (sideways); 07 agiaayush "Village" ×
  sideways vibrant villages. Patrick Jane: hold until the song is
  identified. Credits: ~225 left vs ~250 for all six → the bigger Google
  plan is needed soon.

- **Song focus set for Reel 02+ (user, 2026-12-07):** from the audio sweep the
  user picked B2 (predmet_ai "Peace" original audio), B3 (rank.sss original
  audio), B5 (agiaayush "Village" original audio), plus Sia's "Snowman" and
  "7 Weeks & 3 Days" (from Spotify). Files and IDs: `sounds/README.md`.

- **Reel 01 POSTED 2026-12-07 ~21:35 Pacific** (Sleeping city Aura version):
  Instagram https://www.instagram.com/reel/DgrRG6DBh3U/ , Facebook
  https://www.facebook.com/reel/1886347745744048/ . Caption (`reels/01/caption.txt`):
  "Which world would you stay in? 🌌" + #fantasyworld #dreamcore #surreal
  #fantasyart #aiart. `"enabled"` still false (no schedule yet).
  - **TikTok** (same night, ~21:50): https://www.tiktok.com/@never.places/video/7716804492427054367
    with the AI-generated label on and a custom cover (`reels/01/cover.jpg`,
    underwater world); "Content under review" right after posting (normal
    for a new account). Studio showed the upload as **1440P** and "High-quality
    uploads: HD by default". Learned: the AI label switch is hidden under
    Settings → **Show more**, and turning it on opens a "Labeling
    AI-generated content" dialog that needs **Turn on**; the music copyright
    switch was **off** again (real click on its thumb). All now in the batch
    from `python -m reelpost neverplaces tiktok NN now`.
  - Instagram and Facebook got the default black first frame as cover (the
    user noticed). **Reposted the same night with the cover** (user: "maybe
    just reupload then"): Instagram https://www.instagram.com/reel/DgrSbvVstW5/
    (grid shows the underwater cover, served 1080x1920), Facebook
    https://www.facebook.com/reel/1146376074681138/ (Facebook still uses the
    first frame). How: move the folder's entry in `state.json` from "posted"
    to "replaced", push, `gh workflow run reels.yml -f mode=now -f
    account=neverplaces`. Old Facebook Reel deleted from Facebook web (the
    Reel's More options → Delete works from the user's profile, which
    admins the Page). Old Instagram Reel DgrRG6DBh3U deleted by the user in
    the app (Chrome's Instagram is the.endless.place; web logins to
    never.places are blocked, so Instagram deletions are the user's job).
  - How it was posted (repeat for the first post of any account):
    `gh workflow run reels.yml -f mode=check -f account=neverplaces` first
    (uploads + processes, publishes nothing: "Instagram accepted the video",
    37.2 MB 1440x2560), then `-f mode=now`. Posting by name works while the
    account is off. The bot commits `state.json`.
  - **Resolution right after posting:** Instagram first serves only quick
    H.264 "baseline" encodes (720x1280 in the browser, ~1.3 Mbps); the
    VP9 1080p/1440p versions other accounts get appear later. Re-check the
    Reel page's performance entries (vencode tags) after some hours and
    write down what it settles at.

- 2026-12-07: Instagram sign-up refused **nowhere.visions** (`nowherevisions`
  exists); the user picked **never.places** (free on Instagram and TikTok).

As of **2026-12-07**:
- Repo folder and `account.json` made (`"enabled": false`).
- Flow collection **never.places** (renamed from nowhere.visions) in project "Content Studio":
  `flow.google.com/project/78ab8750-7753-484e-8293-fd36499876c7/collection/daf2bfd9-ded1-45ea-aa71-b73fb96a4364`.
- **Facebook Page "Never Places"**, facebook.com/never.places: created by
  Claude 2026-12-07 from the user's Facebook (first as "Nowhere Visions",
  renamed the same night; the name change asked for the user's password and
  was approved at once; the name is now locked for 60 days). Category
  Digital creator, Page type Creator, bio "places that don't exist". Friend
  invites skipped; marketing emails and "Page notifications on your profile"
  off. Profile picture set; no cover photo yet.
- **Instagram @never.places** (Accounts Center id 17841454861140627):
  created by the user in the phone app 2026-12-07, under the Meta account
  with no email or password of its own, and switched to Creator. Name
  "never places" and profile picture set by Claude from **Accounts Center on
  the web** (accountscenter.facebook.com → the profile count → never.places
  → Name / Profile picture), which edits any account in it without logging
  in as it. Bio isn't there (phone app).
  - Every website route to *log in as* it failed (2026-12-07): the account
    switcher and the Page's "Connect Instagram" window end at a username +
    password form (that window's "Switch accounts" also **logged Chrome out
    of Instagram**); the logged-out login page lists all Meta-account
    profiles and sends an "approve" notification to the iPhone, but
    Instagram then said **"we prevented a login"** (new account, new
    device). Meta Business Suite's "Add Instagram account" also asks for an
    Instagram login (and would put it in another account's portfolio). Don't
    retry web logins on a brand-new account; linking the Page and the bio
    go through the phone app.
- **TikTok @never.places** ("never places"): created by the user in the app
  2026-12-07. **Chrome's TikTok is now never.places** (the user logged in);
  log the.endless.place back in before scheduling its TikToks. Profile
  picture and bio "places that don't exist" set by Claude from the website
  (Edit profile → photo crop → Apply → Save; verified after reload).
- Bio "places that don't exist" and the Page link were done by the user in
  the Instagram app (Edit profile → Profile information → Page → Connect or
  create → Never Places), 2026-12-07.
- **Posting access connected 2026-12-07:** Graph API Explorer → Generate
  Access Token → Edit settings, Never Places + never.places added with every
  other Page/Instagram account left ticked. Page 1458745063992390 →
  @never.places 17841454861140627. `connect` made a Page token that never
  expires; `push-secrets` set NEVERPLACES_IG_USER_ID / _FB_PAGE_ID /
  _FB_PAGE_TOKEN. Soft Spots' check run passed afterwards (access intact),
  and the.endless.place's token still reads its account.

### Where we stopped (2026-12-07, late; the user continues on the other PC)

- Styles: the user likes **S1 Sideways, S2 Rain POV, S3 Impossible object,
  S4 One color**, and the **S5 walker** in its wide version; **S6 dropped**.
  Details, prompts and feedback per style: `docs/style-library.md`.
- Sideways intro card: `neverplaces/intro.py` v4 (smooth rewrite) needs a full
  render and the user's OK. Sideways scenes rotate **clockwise**
  (`transpose=1`) to match the counterclockwise phone turn.
- Walker: v2 wide worlds approved in principle; make every world extremely
  unique; decide how to animate (test plan in the style library).
- Song: `neverplaces/sounds/shader.m4a` (walker). Sideways and the others
  still need songs (build into the file, per the 2026-12-07 decision).
- 2026-12-07 (this PC): the user heard `shader.m4a`: **"fire", keep it in
  mind**, but it is *not* the Minecraft-shader song they want for Reel 01.
  @endervibe.3567 uses a different audio on almost every Reel. His last 15
  Reels hold 6 distinct "Original audio" songs (duplicates found by comparing
  spectra) plus 3 library tracks the Graph API won't serve (The Irrepressibles
  "In This Shirt" 285673875484676, EZ TUNZ "Sleeping city (Slowed)"
  1540214323837006, Kailash Kher "Ek Ram Chaayiye" 1643652499073758). Most
  used: 29005890309030852 (5 Reels; same song as 29754613037474753,
  29431240396469827, 28545958578432563, 29309321862007067); then
  29071600285803629 (2 Reels, = 28999051116392270); and 28043334115341885,
  29078671345099290, 28815397641402812, 39241548625460457 (collabs with
  @umesh__vlog07). Some of his Reel links redirect to @umesh__vlog07.
- **The user's pick (2026-12-07): his song #1 = EZ TUNZ "Sleeping city (Aura
  Version)"** ("so fire", the Minecraft-shader song they meant; for Reel 01).
  The original shader Reels are @pazgtmc's (a comment says endervibe steals
  them); nearly all use the library track **4444426962478085** (654 Reels).
  endervibe's re-upload 29005890309030852 matches it (spectral score 0.69–0.77;
  re-uploads of one song score ~0.7–0.97, different songs ~0.2–0.4). His #2
  (29071600285803629) is The Endless Place's "main" sound.
- Versions (Audiomack, album "Sleeping City", TTN Records, 2026): normal,
  Slowed, Speed Up, Super Slowed, Ultra Slowed, Aura Version, Aura Version
  Speed Up / Super Speed Up / Ultra Speed Up. On Instagram: Aura
  4444426962478085, Slowed 1540214323837006 (3.2K Reels), Speed Up
  4475267399361341 (199 Reels). Re-uploads of the Aura: 27700107993005979,
  28397414509887202; of Speed Up: 29591257440476933, 29537719552550876.
- **Kept by the user (2026-12-07), in `neverplaces/sounds/`** (each the
  ~30 s Instagram clip; the piano one is 40 s):
  `sleeping-city-aura.m4a` (favorite; better than endervibe's re-upload),
  `sleeping-city-speedup.m4a` ("a bit different", keep),
  `sleeping-city-slowed.m4a` ("a bit slower", keep),
  `sleeping-city-piano.m4a` (piano cover by @pianokiwis_tutorial, audio
  29406512398968220: "very unique, could have potential, rarely").
  Rejected: r9.piano's cover, yeongpin's "shader song", a 85 s edit.
- First beat read (`python -m endlessplace.beats`, not yet confirmed by ear):
  Aura ≈ 167 BPM; bass hits 5.19, 8.08, 10.95, 13.83, 16.70, 19.55 (every
  ~2.87 s), then double time 20.97, 22.38, 23.80, 25.21 (~1.42 s), 27.33,
  28.78. Speed Up ≈ 191 BPM, Slowed ≈ 75 BPM (bass 5.83, 9.07, 12.30 …).
- Flow collection never.places holds every sample (style samples S1–S6,
  walker v1 "walker-ref", walker v2 "walker-wide-ref" + 5 worlds × 4,
  sideways 16:9 landscapes). Previews were local only; rebuild with
  `neverplaces/tools/` after downloading images.
- Chrome state left behind: **TikTok = never.places** (log the.endless.place
  back in for its Dec 17 scheduling), **Instagram web logged out**,
  Facebook on the personal profile (not a Page).
- Credits: about 285; nothing animated for never.places yet.
- **Next:** finish the intro and the first style, make Reel 01, post it by
  hand, then `"enabled": true`.
- **Profile picture (user's pick, 2026-12-07):** the floating island with a
  glowing blossom tree in front of a crescent moon (Flow, collection
  never.places, "Floating island with glowing tree", 1:1, 2K).
  `neverplaces/brand/profile.jpg` (1080) from `profile-2k.jpg`. Chosen over
  the galaxy door because it reads better at icon size (circle previews at
  150/77/32 px). Set on the Facebook Page 2026-12-07; Instagram and TikTok
  once they exist. The door image may become the Facebook cover (needs a
  wide version).
- To decide: which 3–4 styles to start with (`docs/style-library.md`, S1–S6),
  the song per style, the post time (17:00 Pacific proposed).
- Credits: about 285 Flow credits left; daily posting here needs the
  bigger Google plan.
