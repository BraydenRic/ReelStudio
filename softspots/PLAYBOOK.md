# Soft Spots playbook

How the work is actually done, what the user decided, and what went wrong
before. **Update this file whenever something new is learned or decided**
(the user asked for this explicitly, 2026-12-06), and keep "Status" current.

## Status (update every session)

As of **2026-12-06**:
- Reels **01–37** exist in `scenes/`. Instagram/Facebook have posted 01–06.
- TikTok has **03–37 scheduled** (01–02 already up), last one **Dec 22 12:00**.
- **The queue runs out Dec 22 at 12:00 on every platform.** The first empty
  slot is **Dec 22 19:00**, so new Reels must be imported, pushed and
  TikTok-scheduled before then. Idea from 2026-12-06: a Christmas batch
  (Christmas morning, wrapping presents, Christmas Eve, snowed in).
- 08–13 are the older bright "calm futuristic" style; the user chose to keep
  them (not everything has to match). 14+ are dark/cozy themed sets.

- **2026-12-13: rework decided** (user): the "where are you ___ing the hardest" stills got
  ~130-160 views each and 0-1 shares (`docs/growth-plan.md` → Account review). Next format:
  animated, made to be sent to a friend ("pick the cabin you and your best friend get snowed in
  at"), possibly dreamcore-styled. New template = images first, user OK before video.

- **2026-12-13 night: rework images, round 1** (user: "go ahead"; also wants more variety and
  "unhinged" experiments). Three concepts × 6 scenes, uniform-dreamcore style (the.same.street's
  style core + `samestreet/brand/u-style.jpg` attached to every prompt), and **every scene shows
  two of something** (two chairs, bikes, swings, lit windows, rings, open doors) so it reads "for
  you and your friend" with no people: A "pick the dream house you and your best friend live in
  forever", B "pick where you and your best friend are snowed in for christmas", C (unhinged)
  "you and your best friend are trapped here for a week. pick one". Prompts and picks:
  `explore/2026-12-13-bestie/prompts.json`, `picks.json` (thumbs local). Flow **/u/5/** (the
  Ultra account, 8,125 credits, resets Jan 8), project **"soft spots bestie"**, NB3 2k High x2,
  0 credits. B was the strongest set; A's road house and pool house were weak and were rewritten
  (house on a hill with two swings; two houses on two clouds with a bridge). Approval sheet in
  Downloads ("SOFT SPOTS bestie - images for approval.jpg"). **Waiting for the user's OK before
  any video.**
  **Faults:** Flow clears the attached reference after every send, and the picker sometimes only
  highlights the asset: click the asset, then "Add to prompt" if it is shown, and check one
  thumbnail is in the bar before Enter (an eval that throws otherwise caught one miss). The new
  project opened in **Video** mode (Frames): switch to Image first. Retried tiles jump to the top
  of the grid, so name downloads by content, not by grid order. The grid's `img` sources are
  288x512 webp thumbnails only (no size parameter works): use them for picking, then download the
  picks from each tile at 2K. `pkill -f <script name>` kills the calling shell too: stop servers
  by PID.
- **Round 2/3 (user: "are these the best possible things we could possibly get though?" → no):**
  round 1's "two of something" cue was invisible at phone size, framing was flat (small subject,
  centred, eye level), and some ideas were generic. Fixes that worked: **two friends seen from
  behind, faces not visible, matching outfits**, "bold cinematic composition, main subject big
  in the frame, strong foreground", and a camera line per scene (low angle / high angle / over
  the shoulders); bigger impossible ideas (real-size gingerbread house, hill-size snow globe,
  hot spring under the northern lights, playground tower into the clouds, ball-pit ocean).
  **Fault:** "two small friends" made Flow draw **children**; "two young adult friends in their
  early twenties (adult proportions, not children) … small in the frame" fixed it (r3-*).
  Picks in `picks.json` (B_v2, C_v2); sheet "SOFT SPOTS bestie - images v2 for approval.jpg".
- **User check (2026-12-13): "some things don't really make sense like the clothes on in the hot tub"**:
  check every scene for real-world logic, not just looks. Fixed (r4-*): hot spring = swimwear +
  knit beanies, bare shoulders, steam (not sweaters); bouncy castle = friends in socks, sneakers
  behind them (not shoes on and shoes on the grass). **Hook question (user: best friend or
  partner?)**: Claude's call = **"your person"** for the cosy Christmas set (means best friend OR
  partner, so singles send it too; mixed pairs read either way) and **"best friend"** for the
  unhinged trapped set; compare shares with `scripts/reel_stats.py` and follow the winner. Sheet
  v3 in Downloads.
- **User (2026-12-13): "I don't like your person … sounds weird."** → **both hooks say "best
  friend"** (decision; don't propose "your person" again). **Fault:** sheet v3 showed a staircase
  as B5: tiles were saved by grid position while a newer generation was still arriving, and the
  check image was misread. Rule: identify every saved tile **by looking at it** (label a strip of
  the newest tiles, then name files), never by position alone. Sheet v4 in Downloads is checked.
- **User (2026-12-13): C1 poolrooms "doesn't really go with the rest of the vibes"** (the only indoor,
  cool white/teal scene among outdoor pastel skies). Replaced by an endless field of identical
  trampolines with both friends mid-jump (r5-trapped-01b; runners-up: a stadium-size carousel, a
  house-size rubber duck in a round pool). The ball pit (also indoors) was swapped for the duck
  in the same pass. **Rule: one set = one shared setting family** (all outdoor under open sky, or
  all indoor), so the 6 cuts feel like one world. Sheet v5.
- **User (2026-12-13): "it doesn't even look like you're trapped … maybe six could be better."**
  Hook must match the images: open, fun impossible places ≠ "trapped". **C hook is now "you and
  your best friend get to spend a week here. pick one"** (sendable as "we're going to #3"). C6
  staircase (common, tiny figures, not a place to spend a week) → **two friends lying on a soft
  cloud floating just above the lawn** (r6-week-06b; runners-up: a waterslide spiralling out of
  the clouds, a mountain-size Ferris wheel). Sheet v6 checked by eye.
- **Batch 2 (2026-12-13 ~23:30, user: "since I'm leaving my computer on overnight … how many more
  reels do you want to generate now?")**: 6 more hooks × 6 scenes (36 prompts, NB3 2k High x2, no
  failures; ~100 NB3 prompts used that day in total): D "pick the house you and your best friend
  live in when you're 80" (elderly friends, golden hour), E "… stranded on an island. pick one
  thing to bring" (one item per island), F "pick the superpower you and your best friend share",
  G "pick the job you and your best friend have in another life" (cloud harvest, moon polishing,
  lighthouse, cake bakery, hanging stars, painting a rainbow), H "… ultimate sleepover" (night),
  I "pick the road trip you and your best friend take this summer". Picks in `picks.json` →
  `batch2`; all 8 Reels on one sheet "SOFT SPOTS bestie - ALL 8 REELS for approval.jpg".
  **Fault:** a late tile from an earlier prompt shifted the whole grid by one again; fixed by
  renaming after checking each set by eye. **Fault:** an apostrophe ("you're") broke ffmpeg
  drawtext: titles now go through `textfile=`.
- **2026-12-14 overnight: all 8 bestie Reels built as previews** (user OK on the images
  2026-12-13 night: "You can animate them overnight"). Method, repeatable:
  * Flow (`/u/5/`, project "soft spots bestie"): each approved still → Animate → Omni 1.2
    Flash, **3 s = 9 credits**, 720p; 48 clips = 432 credits. Motion prompts in
    `explore/2026-12-13-bestie/video-prompts.json`; procedure in `docs/google-flow.md` →
    "Animating many stills reliably".
  * `explore/2026-12-13-bestie/process_clips.sh`: RIFE to 30 fps, slowed only when the slot is
    longer than the clip ((slot + 0.1) / 2.95), then Real-ESRGAN to 1440x2560 → `reels/<R>/0N.mp4`.
  * **`make_covers.sh` (needed for every video Reel):** without a cover, the question screen
    plays scene 1 blurred for the whole 3.627 s intro, but 01.mp4 only covers scene 1's 2.633 s
    slot, so **the intro froze for ~0.9 s** (caught with ffmpeg `freezedetect` on all 8). Fix:
    `reels/<R>/cover.mp4` = scene 1's raw clip, RIFE-slowed to 3.73 s and blurred with the
    builder's own `_blurred()`, so the intro looks the same and keeps moving.
  * `python -m softspots preview reels/<R>` → `out/<R>.preview.mp4` (1440x2560, 30 fps,
    21.67 s). Checks run on every preview: freezedetect (none left), intro + mid-slot contact
    sheet, full-res crops of text over white clouds (labels and numbers stay readable thanks to
    the darker glow).
  * Previews in Downloads ("SOFT SPOTS bestie - <R> <theme> PREVIEW.mp4"). **Not posted or
    scheduled: waiting for the user's review.** When approved, each Reel replaces a queued old
    one (old queue kept as backup), TikTok too.

- **2026-12-14: user likes the 8 previews, but the opening text was "a little bit too wordy".**
  Rule: **the hook is just the situation, 5-8 words, two lines at most** (the original hooks were
  ~6 words); the scene numbers and the caption already say "pick one". New hooks: B "snowed in
  with your best friend", C "one week here with your best friend", D "you and your best friend at
  80", E "stranded with your best friend. bring one" (the labels are items, so it needs the verb),
  F "pick a superpower with your best friend", G "you and your best friend in another life",
  H "sleepover with your best friend", I "road trip with your best friend". Previews rebuilt.

- **2026-12-14 ~21:10, user OK by voice:** new text "not bad", "maybe have a better font", "replace
  the very next scheduled ones … you can push the other stuff instead of just removing … push that
  back a few days". Done:
  * **Font: Fraunces** (soft 100, weight 650, optical 72, wonky off; `overlay.py` `FONT_AXES`),
    question 85, number 67, label 63 (1080-wide units). Picked on real frames against Inter,
    Instrument Serif (too thin), DM Serif, Nunito, Fredoka, Outfit, Bricolage. Applies to the old
    queued Reels too when GitHub builds them (their TikTok copies keep Inter). Numbers now use the
    labels' darker glow: they were faint on pale pink skies.
  * **Finished Reels in the queue:** a scenes folder may hold `reel.mp4` (song inside) +
    `caption.txt` instead of scenes; the bot posts it as is. Reason: the clips are ~100 MB per Reel
    (800 MB for 8), the finished file ~40 MB. Built with
    `PYTHONPATH=. python softspots/explore/2026-12-13-bestie/to_queue.py`.
  * **Order:** `17a`-`17h` sort after 17 and before 18: snowed in, stranded, sleepover, superpower,
    at 80, road trip, another life, one week here. Old 18-37 keep their names and follow, ~4 days
    later (2 a day: new ones to ~Dec 18, old ones to ~Dec 28) on Instagram + Facebook.

- **2026-12-14 21:27, by voice: "these text descriptions are pretty bad … make them more clear,
  extremely clear."** The shortened hooks had lost the instruction, and only 3 of 8 Reels had
  labels. **Text rules now:**
  * Opening = short headline (`question.txt`, two lines) **+ a smaller line saying exactly what to
    pick** (`instruction.txt`: "pick one thing to bring", "pick where you sleep").
  * **The headline is a full sentence that sets the scene** (user, 21:56: "completely clear what
    it's asking, like, you're snowed in with your best friend, pick where you stay"): "you're stuck
    on an island with your best friend" + "pick one thing to bring". Not a fragment ("snowed in
    with your best friend"). Instruction size 76. The post caption opens with the same
    instruction ("pick where you stay 👇 comment your number").
  * **Every scene of every Reel has a label** (`labels.txt`): a plain thing or verb that answers the
    instruction ("walk on clouds", not "cloud walking"; "run a cake shop", not "cake bakers").
  * Sizes (1080-wide units): question 92, instruction 66, number 84, label 74; a faint dark fade
    from the top edge behind labels (alpha 42; 105 made pink skies look stormy).
  * Check all the text as stills first: `explore/2026-12-13-bestie/text_sheet.py` (seconds),
    then `to_queue.py` (~5 min).
  * **User OK by voice, 22:18** ("I'm happy with these. Let's replace the very next reels with those
    and then move the reels that we replaced to later"): final files committed, workflow (disabled
    21:30-22:20 so old text couldn't post) enabled again. While text is still being reviewed,
    `gh workflow disable softspots.yml` is the safe pause. Commit finished videos only once
    approved (~320 MB a round).
    **17a posted 22:24** (https://www.instagram.com/reel/Dg9YJ8UP36J/ + Facebook), the first
    `reel.mp4` folder through GitHub. 17b next. 
  * **TikTok swapped the same night (23:05).** TikTok was ahead of Instagram (next was Reel 23).
    New 17a-17h: Dec 15 12:00 → Dec 18 19:00. Old 31-37 unchanged (Dec 19 12:00 → Dec 22 12:00).
    The displaced 23-30 moved to Dec 22 19:00 → **Dec 26 12:00** (last one).
    **How to move a scheduled TikTok:** Studio can't change the time (the "..." menu only has
    Delete), so schedule the new copy, confirm it in the list, compare thumbnails old vs new, and
    only then delete the early copy by its video id. "..." opens with a real click (hover alone
    is unreliable), then Delete → Delete in the dialog.
    **Batch:** `explore/2026-12-13-bestie/tiktok_batch.py` (reelpost's script, AI label on), ~1 min
    per Reel, 3 per Browser MCP call; 16 checks in one evening was within the limit. **The music
    check is usually already on: read it before clicking**, a blind click turns it off. The list
    loads while scrolling, so confirm by scrolling it all or searching the caption.
    Instagram/Facebook and TikTok now show different Reels after Dec 18; that's fine.

- **2026-12-18 — Soft Spots V2 Upgrade (Unblurred Animated Hook + 6 All-Animated Options, `21.66s`, `Ark Patrol - Let Go`):**
  - **Opening Hook (`cover.mp4`, `3.627s`):** Replace blurred scene-1 intros with a **sharp, unblurred scroll-stopping animated hook clip** (e.g. POV snowy timber cabin door swinging wide open into a blazing hearth right into the `3.627s` drum drop). `softspots/reel.py` already skips blur whenever `cover.mp4` exists; `softspots/overlay.py` updated to `QUESTION_SCRIM_ALPHA = 30` and `NUMBER_TOP_Y = 275 * SCALE` (clear of IG top bar).
  - **6 All-Animated Options (`01.mp4..06.mp4`, `21.66s` total):** Keep `@softspots3`'s exact **`Ark Patrol - Let Go`** song (`softspots/out/song-1246341937166910.m4a`, `-1.1 dB`) and measured 7-hit beat timings (`[3.627, 6.260, 9.385, 12.689, 15.897, 18.525, 21.660]`). **Pure clean song only** — ZERO AI ambient background noise (Veo ambient hiss overpowered rooms), and **NO closing 2×2 recap grid**.
  - **CRITICAL FAULT FIX — Zero Indoor Snow/Rain Particle Leaks:** `Veo 3.1 - Lite` smears falling-snow / falling-rain / blizzard words (EVEN inside negative constraints like *"zero snow specks"* or scenic words like *"snowy alpine peaks"*!) globally across dark indoor walls & floors. **NEVER** include ANY `snow`/`rain`/`winter`/`storm`/`blizzard`/`speck`/`particle` token anywhere in a `Veo 3.1 - Lite` prompt for an indoor room: keep snowy pines/frosted glass inside the `Nano Banana 3` still, animate ONLY localized interior warmth (firelight, candles, fairy lights, rising mug/bath steam, breathing pet, gentle dolly push-in) with purely positive clean-interior wording, and ALWAYS gate every clip through `scripts/qa_full.py --crop 0.0,1.0 --no-sync --check-indoor-specks` (motion-invariant `9×9` true-speck detector, `<= 4.0`).
  - **Queue Cleanup (2026-12-19 01:30 PT):** Archived old static-photo `softspots/scenes/18–37` into `softspots/scenes_archive/` per owner instruction (so zero low-quality static slideshows post) and queued **`17i-midnight-storm-shelter`** (6-option `21.67s` V2 all-animated prototype) for **Dec 19 12:00 PT**!

## The user's decisions (with dates)

- **Format:** only text is the question and a small number per scene. Font
  Inter. Cuts on the song's hits. Push-in 4%. (2026-12-03/04)
- **Song** "Let Go" by Ark Patrol, baked into the file, -1.1 dB. (12-04)
- **Caption:** `comment your number 👇 #aesthetic #vibes #cozy`. (12-04)
- **Two posts a day, 12:00 and 19:00 Pacific**, on Instagram, Facebook and
  TikTok. (12-04)
- **Every Reel a different theme.** It doesn't need one look across the
  account, and a question can come back later with a new theme. Favorite
  vibes: dark, cozy, warm, nostalgic; winter and Christmas; rain, fog, snow
  (e.g. "which path are you walking down?" with foggy/rainy/snowy paths). (12-04)
- **Verify every image before using it; regenerate weak ones.** (12-04)
- **No outside timer** (cron-job.org was offered): posts going out late is
  fine. Don't re-propose unless slots start getting skipped entirely. (12-05)
- **Make images in Google Flow, not Gemini:** Flow images cost nothing and
  come 4 per prompt; Gemini images use the user's chat usage. (12-06)
- **Keep these docs updated often** so other sessions and PCs don't repeat
  mistakes. (12-06)

## Making a new set of Reels

1. **Pick themes.** Add entries to `themes.json`: question, `thing`, `mood`
   and 6 `scenes`. Rules: the theme must differ from every other Reel
   (compare with existing ones, e.g. the rain Reel was changed to porches and
   greenhouses because "rainy window" was too close to the snow-window Reel);
   the 6 scenes of one Reel must look clearly different from each other.
   Prompt = `prompt_template` with the scene, mood and thing filled in.
2. **Generate in Google Flow** (see `docs/google-flow.md`): one prompt per
   scene, Nano Banana 2.1, 9:16, x4, then pick the best of the 4. Download
   the pick at **2K** (Download media → 2K Upscaled = 1536×2752, free; 1K is
   the small original).
3. **Review every image at about 600 px wide** (three side by side with
   ffmpeg `hstack`), not on a tiny contact sheet. Reject and regenerate for:
   - readable text: shop signs, book titles, labels (AI misspells them, e.g.
     "CIDES"), billboards
   - logos/brands: car steering wheels (Volvo twice), transit roundels
   - people: hands on a wheel, blurry café customers, photos on a wall
   - AI glitches: two moons, warped car interiors, impossible geometry
   - dull or off-mood shots, or two scenes in one Reel that look alike
   Fix the prompt for the flaw ("no shop signs or lettering on any
   building", "empty, closed-for-the-night café", "plain steering wheel with
   no logo, no hands", "screen shows only soft abstract light").
4. **Import:** put the 6 picks in a folder as `0.jpg`…`5.jpg` with
   modification times in that order (`touch -d @<n>`), then
   `python -m softspots import "<question>" --downloads <folder> --pattern "[0-9].jpg"`.
   Import orders by modification time, so set the times first.
5. **Check one render:** `python -m softspots preview <folder>` and look at a
   frame of the opening screen (long questions wrap) and a scene.
6. **Commit and push.** Other bots push to main too, so
   `git pull --rebase origin main` first. The new folders join the queue.
7. **Schedule them on TikTok** (next section).

## Scheduling TikTok

1. `python -m softspots tiktok-files` makes copies with the song inside in
   `Downloads/softspots-tiktok` (only Reels not exported yet).
2. Start the server: `python -m softspots.serve` (port 8765). Browser MCP
   can't upload files of 5 MB+, so the page fetches from this server.
3. For each Reel, `python -m softspots.tiktok_studio <reel> <YYYY-MM-DDTHH>`
   prints one Browser MCP batch: upload, caption, schedule date/time, music
   check on, **a guard that stops before "Schedule" unless both checks say
   "No issues found" and the slot and caption are right**, then Schedule.
   Two Reels per call stays under Browser MCP's 5-minute limit.
4. Slots: TikTok gets the same Reel in the same slot as Instagram. Reel n
   posts one slot after Reel n-1 (12:00, 19:00, 12:00, …).
5. Gotchas:
   - **Content check limit:** about 17 checks a day ("You've reached your
     check limit for today"). Stop and finish the next day; don't schedule
     unchecked (the user agreed to wait, 2026-12-05).
   - **Music copyright check switch** is sometimes off on a new upload.
     The batch turns it on and waits for the result.
   - Leaving an unfinished upload opens a "leave site?" dialog:
     `dialog accept`.
   - The content list can show a stale list; `reload` before checking.
   - Scheduling works at least ~25 days ahead (an earlier claim of a 10-day
     limit was wrong).
   - Never click "Post now". If a "Continue to post?" dialog appears, Cancel.

## Posting limits and frequency (researched 2026-12-06)

- **Instagram API:** 50 published posts per rolling 24 h per account (Meta's
  Content Publishing guide; one Meta page says 100, older posts say 25).
  `GET /<IG_ID>/content_publishing_limit` shows live usage.
- **Facebook Reels API:** 30 Reels per Page per rolling 24 h.
- **TikTok Studio:** no published posting cap found. The real limit is the
  content check, about 17 a day.
- **Frequency advice** (blogs, not official): new accounts do best at about
  1 Reel a day. More than 2–3 a day early on tends to split reach between
  posts or draw a review. Consistency beats volume.
- Discussed 4 a day (2026-12-06). Recommendation: stay at 2 a day until the
  account has a few weeks of data, and spend the free Flow images on quality
  and a buffer instead.

## Mistakes not to repeat

- **Guessing UI click paths.** Check the live page (Browser MCP snapshot) or
  official docs first, or ask for a screenshot. The user hates guessed steps.
- **Stating limits without checking** (TikTok's "10-day" window was wrong).
- **Small contact sheets** hid signs, logos and people; review at ~600 px.
- **Themes that overlap** across Reels, or scenes that repeat within one.
- **Wrong weekday names** in schedules: check with a calendar or Python.
- **Gemini (old method) pitfalls**, if it's ever used again: one new chat
  per image (in the same chat it edits the last image); at most 3 images per
  Browser MCP call; downloads sometimes arrive late or not at all, so match
  files by time and re-download from the chat by its URL; it can refuse
  "real photograph" wording (use "photorealistic image, like a real photo").
- **Bright "calm futuristic" prompts** (`GEM_INSTRUCTIONS.md`, `PROMPTS.md`)
  are retired; the user found them too bright and samey.
- **2026-12-19 V2 All-Animated Aesthetic Rules (user voice review):**
  1. **Minimal 1-line cover hook ONLY (`instruction=""`)**: Keep it ultra-clean and direct — e.g. `"pick your glasshouse room"`, `"pick your sleeper cabin"`, `"pick your quiet retreat"` — NEVER double-stack a dramatic setup sentence on top of an instruction.
  2. **Numbers ONLY on photoreal rooms (`1`..`6`, `labels=["", ...]`)**: Do NOT put wordy sub-labels like `"bamboo courtyard suite"` under the room number on self-explanatory rooms; empty labels also drop the dark top fade so the full-brightness animated room shines cleanly.
  3. **Ultra-slow, hypnotic ambient motion ONLY**: Explicitly prompt calm, barely perceptible drift (gentle lamp glow, faint curling steam, whisper-soft breeze). Never allow fast-racing fog, gusty whipping curtains, or jittery wind outside windows — fast motion feels stressful instead of relaxing.
  4. **Zero-forbidden-token rule on `Veo 3.1 - Lite` interiors**: Never include `snow`, `rain`, `storm`, `blizzard`, `winter`, `droplet`, `speck`, `spark`, `particle`, `dust`, `ash`, `ember`, `tripod` (or substrings like `whitewash`/`washi`/`sparkling`) anywhere in indoor prompts; start rooms with `"Still stationary architectural frame, zero camera movement."`
