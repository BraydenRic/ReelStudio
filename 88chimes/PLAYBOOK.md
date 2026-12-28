# 88chimes (@88chimes): satisfying 3D made in Blender

Started 2026-12-12. Name picked by the user ("88" = the keys on a piano) after
five rounds of checks (`docs/growth-plan.md` → Idea 16). **Multi-template, like
never.places** (user: "a bunch of different templates for clean Blender
satisfying videos … explore different genres and themes"). Template 1 = the
marble music Reels, exact recipe in `marble/README.md` → "NEW SONG: the exact
recipe". Other Blender formats come later (user: "keep that in mind").

## Creative Direction Lock (2026-12-28 Owner Review + Analytics)

- **ZERO `"guess the song"` Reels:** Outperformed 25× by unfinished-suspense physics outcomes (`#33` 1,687 views / `12.5s` watch, `#35` 1,357 views / `14.5s` watch vs `33–106` views for song guesses).
- **APPROVED WINNERS TO DOUBLE DOWN ON:**
  1. **Color-Faction Territory Turf Wars** (e.g., *cyan, coral, or gold — who takes the hex board?* — proven breakout format & explicitly praised by owner).
  2. **Multi-Marble Elimination Battle Royales** (e.g., *64 marbles, shrinking ring — only 1 survives*, or rising-gravity last-survivor arenas where viewers root for a marble to survive).
- **REJECTED / AVOID:** Abstract spawn-on-bounce lock (`#40`, dropped) and shrinking-polygon single-marble bounce (`#43`, dropped) — lack an immediately readable, high-stakes hook.

## Setup

- **2026-12-12: Instagram @88chimes** made by the user in the phone app and
  switched to a professional account by the user. Accounts Center id
  17841473121529216 (it sits in the user's Meta account with the others).
- **2026-12-12: Facebook Page "88 Chimes"**, facebook.com/88chimes, made by
  Claude from the user's Facebook (/pages/create, the personal profile was
  active): category Digital creator, Page type Creator, bio
  `oddly satisfying 3D 🎐`, handle 88chimes, picture `brand/profile.jpg`.
  Friend invites skipped; marketing emails and Page notifications off. The
  browser tool's `upload` takes a WSL path (a Windows path fails with ENOENT).
  Afterwards Facebook was acting as the new Page: Accounts Center redirects to
  "Switching accounts" → Continue (back to the personal profile).
- **2026-12-12: Instagram name `88 chimes` + profile picture** set by Claude
  in Accounts Center on the web (account_overview → 88chimes → Name / Profile
  picture → Upload new photo → Save). Verified on the live profile.
- Profile picture `brand/profile.jpg`: the glass candy-red marble, from the
  approved Snowman course (`marble/snowman-inst3/course_photo.blend`, frame
  1323 = video frame 1250) re-rendered as a still at 400% with a border crop
  (x 400-780, y 1065-1445 of 1440x2560), 256 samples, **motion blur off** (the
  video's shutter smeared the ribbon), 1520² → 1080². Master
  `brand/profile_1520.png`.
- **2026-12-12: bio + Page link done by Claude from the website** after the
  user logged Chrome's Instagram into 88chimes:
  - Bio `oddly satisfying 3D 🎐`: instagram.com/accounts/edit → Bio → Submit
    (verified after reload). "AI-generated profile" switch left off.
  - Page link: facebook.com/88chimes → Switch Now (act as the Page) →
    facebook.com/settings/?tab=linked_instagram → Connect account → Connect →
    messages switch left on → Continue → popup "Log in as 88chimes" (name
    checked; JS `.click()` needed) → "Adding this Instagram profile to your
    business portfolio" (portfolio "88chimes", only the user) → Add. Shows
    "Connected Instagram" → 88chimes.
- **2026-12-12: posting access.** Graph API Explorer (app Soft Spots Poser) →
  Generate Access Token → popup → Edit settings → ticked 88 Chimes
  (1470912802774574) and 88chimes (17841473121529216), the other 4 + 4 left
  ticked → Continue ×2 → Save (all popup buttons via JS `.click()`).
  **Fault:** with Facebook still acting as the Page, the popup opened on
  "Switching accounts" and its Continue could not be clicked (no click, no JS
  match). Fix: switch back to the personal profile in a normal tab first
  (open accountscenter.facebook.com/profiles → Continue), then Generate.
  Then `FB_USER_TOKEN` copied from `samestreet/.env` into `88chimes/.env`,
  `python -m reelpost 88chimes connect` (Page token never expires),
  `push-secrets` (CHIMES88_* set; env names can't start with a digit, hence
  the prefix), workflow lines added. Checked: the token's grants still reach
  all five Pages with their Instagram accounts (me/accounts comes back empty
  for these newer Pages; `connect` reads the grants instead).
- **2026-12-12: TikTok @88chimes** made by the user (its own login; which
  one is in Claude's private memory, not here). Nickname "88chimes" (TikTok
  locks the nickname for 7 days after it's set: changeable from Dec 19).
  Picture + bio `oddly satisfying 3D 🎐` set by Claude from the website
  (profile → Edit profile). **Faults:** the browser tool's `fill` put the
  bio text in the box but TikTok saved nothing, and the photo picked in the
  same save was dropped too; `click` the Bio box + `type` the text works.
  Do the photo as its own save: Choose File → Apply → Save. Verified by
  reopening Edit profile (bio) and the avatar image itself (the profile's
  "No bio yet." and the logged-out page lag behind).
- Chrome's Instagram and TikTok are now logged in as 88chimes (2026-12-12).
- **2026-12-12 (23:09 Pacific): Reel 01 posted** ("post it now … get one out
  today", user). Snowman marble music, caption `guess the song 🎐`, cover =
  frame 780. The crf-16 master already fit Instagram (peak 18.8 Mbps per
  second, AAC 48 kHz), so it went up byte for byte. `next --check` dry run,
  then `next`: Instagram https://www.instagram.com/reel/Dg4TqsquM77/ ,
  Facebook https://www.facebook.com/reel/2968600626851579/ . TikTok via
  Studio "Post now" (`reelpost 88chimes tiktok 01 now`): cover uploaded,
  **AI label left OFF** (new `"ai_generated": false` in account.json: these
  are Blender renders, not AI video; the Flow accounts keep it on), music
  copyright check and content check both "No issues found",
  https://www.tiktok.com/@88chimes/video/7718683038049242381 ("Content under
  review, Only me" right after posting, normal for a new account).
  `"enabled"` stays false until the user has checked it on the phone and
  the next Reels exist.
- **User's next steps (2026-12-12):** next marble song = **"Pompeii" by
  Bastille** (recipe: `marble/README.md` → NEW SONG; user ear-checks the WAV
  first). But first the user wants to **explore other Blender formats** for
  this account ("before we start actually working on that, I want to try
  maybe exploring some other Blender stuff").

- **2026-12-13: Reels 02-03 scheduled** (user: "these look good … both
  scheduled to post"). `"enabled": true`, noon Pacific like the other video
  accounts. 02 = Sweden music box (`reels/02`, cover frame 560 = comb + pin
  cylinder, `post.json` not_before Dec 13 12:00); 03 = Last Christmas marble
  (`reels/03`, cover frame 640 = marble among the red/gold/green bars,
  not_before Dec 14 12:00). Caption `guess the song 🎐` for both. Both masters
  went up byte for byte (peaks 22.0 / 14.0 Mbps per second, under the 25 cap;
  AAC 48 kHz). Slot check simulated: the 23:09 Dec 12 post does not fill the
  Dec 13 noon slot (a post only fills a slot at or before it). `next --check`
  on 02 (hold lifted locally only): Instagram accepted it, nothing published.
  **TikTok scheduled in Studio** (`tiktok 02 2026-12-13T12`, `tiktok 03
  2026-12-14T12`): both 12:00 PM Los Angeles, cover uploaded, AI label off,
  music + content checks "No issues found". First schedule on this account
  showed "Allow … saved for scheduled posting" (the batch clicked Allow).
  **Faults:** Chrome wasn't running, so Browser MCP said "No browser is
  connected": started it from WSL with `cmd.exe /c start "" "C:\Program
  Files\Google\Chrome\Application\chrome.exe" <url>` (run from /mnt/c);
  the extension connected by itself, TikTok was still logged in as 88chimes.
  On 03 the music-check switch stayed off after the batch's pointer-event
  click (the guard stopped before Schedule, as designed); Browser MCP `click
  "[data-e2e=copyright_container] .Switch__root"` turned it on. Record the
  TikTok links in state.json after they post.

- **2026-12-13: Christmas music box demo (Carol of the Bells)** (user: "is there any way we can
  make it more unique … show me … a little demo"). Notes: TheoryTab `NlamklBVgDM`
  (John Williams page = the traditional Leontovych tune, G# minor, 154 bpm) →
  `marble/musicbox/carol.raw.json`; `preview_songs.py carol --calm --pad --notes` → audio
  `carol_musicbox_calm_pad.mp3` (Sweden 1f settings) + `scene/carol_notes.json` (new `--notes`
  flag: plucked notes for the scene; rebuilt Sweden's file identically). Scene:
  `build_scene.py <out.blend> carol_notes.json xmas` (50 teeth, 283 pins, 26.5 s; other-tune
  pins now a fixed 540). **xmas look:** room HDRI × (0.45, 0.55, 0.85) at 0.22 = blue dusk
  windows; window lamp 70 W cold; candle flame material (the asset's own flame meshes) emissive
  160 + 6 W point; a dark green cone tree with 420 fairy lights (left, behind) + a 70-light
  garland; warm "Fireside" area light 28 W front-left (without it the box was a silhouette);
  compositor fog glow (threshold 2.5, strength 0.25). **Lights that play the song:** each comb
  tooth glows warm (emission 14, object property `glow` keyed by `flash_keys`: 1.0 on the
  pluck, 0.35 after 0.1 s, off by 0.6 s) and each playing pin sparkles (gold metal, emission
  300 × glow, idle 0.002). **Faults on the way:** pins idle-glowing at 0.07 lit the whole
  cylinder; a pale non-metal pin base read as glowing in the box light; flash 2500 blew the
  fading pins (fast notes: several fade at once while turning over the top) to white streaks;
  the pin flash alone hides under the tooth at the moment of the pluck, hence the glowing
  teeth. Rough preview (34 %, 16 spp, every 2nd frame, ~13 min) → Downloads
  "MUSIC BOX - Christmas demo ROUGH (Carol of the Bells).mp4" + "… demo stills.jpg".
  Waiting for the user's verdict before any final render.
- User on the demo: "not horrible … even more Christmas themed". Added (xmas flag): 64 red /
  gold / silver ornaments + an emissive gold star on the tree, 520 snowflakes falling outside
  (looping keyframes + noise sway, beyond the garland), a holly sprig with berries on the table,
  a 48-light garland at x=-1.3 so the macro shots (looking along -x) keep fairy lights in the
  background, a gold snowflake on the lid velvet. **Fault:** `box()` bakes its loc into the mesh,
  so rotated pieces must be built at the origin and moved (the first snowflake came out scattered).
  New stills in Downloads "MUSIC BOX - Christmas demo stills.jpg".
- User on demo 2 (2026-12-13): "too many beats … it doesn't even sound like the Christmas song
  that much … the music box could maybe be Christmas theme colors". Audio: new
  `preview_songs.py --sparse` = melody + one soft bass note per chord (calm's rolled chords added
  196 notes under Carol's 87-note tune; now 136 plucked notes, 18 pitches, 36 teeth):
  `carol --sparse --pad --notes`. Colours (xmas): case = `dark_wood` scan × (1.0, 0.10, 0.15)
  under the lacquer coat (light oak × red read orange/toy-like under the warm light, 2 tries),
  gold-leaf inlays, emerald velvet (0.006, 0.075, 0.030) under the gold snowflake.
- User (2026-12-13): "a shit ton of detail for all of the things … the tree and the background
  needs to be extremely high definition". The music box's cone tree is now the **real fir**
  (`marble/xmastree/fir.py`: Poly Haven variants a+b joined and turned 2.2 rad apart for a fuller
  tree, 1.8 m), 420 fairy lights + 64 ornaments placed on real needles (alpha-checked).
  **Fault:** decorations hung around the scene origin (the music box) because matrix_world was
  stale after moving the tree: `view_layer.update()` in `load_fir`. Front gold plate: raised
  border + two small snowflakes (`snowflake()` helper); a green gift with gold ribbon/bow left
  of the box.
- **Final render started 2026-12-13 15:09** (user: "go ahead and render it … as long as it's
  perfect and Christmas themed and the audio is perfect and recognizable"). Checks first: melody
  bar by bar = the real tune (bars 1-4 the 5-4-5-3 ostinato, 5-8 the descending answer, 9-12 the
  rising 5-#6-#7-1-2-3 run, 13-20 the low 3-2-3-1 ending); melody velocity 100 vs bass 50, pad 20;
  stills at room/lid/crane/entry/mid-tune/end. Blend `marble/musicbox/scene/carol_final.blend`,
  audio `carol_final_audio.wav` (distance mix of `carol_musicbox_sparse_pad.mp3` with
  `carol_listener.csv`), 1594 frames → Temp\carol_final_frames. Detached job
  **`marble/render_job.sh`** (new, generic: overnight_queue's safeguards for one render) →
  Downloads "MUSIC BOX - Carol of the Bells FINAL.mp4"; status in `marble/render_job_status.txt`.
- **Done 2026-12-13 19:11** (4 h; ~8-9 s/frame, the last ~15 frames ~30 s while other Blender
  jobs shared the CPU). Checked: 1594 frames 1440x2560 60 fps, 26.57 s, 11.4 Mbps, AAC; luma
  steps <= 7 and only on the bass-note glow flashes (one per bar, intended), audio -84 dB at the
  end, peak -6.4 dB.
- **2026-12-13 20:00: Reel 04 scheduled** (user: "this one's pretty good. Should we schedule
  that one"). `reels/04`: the master byte for byte (peak 21.8 Mbps/s, AAC 48 kHz), cover frame
  300 (red box, gold snowflake lid, lit tree, candles, snow), caption `guess the song 🎐`,
  `post.json` not_before **Dec 15 12:00** (Instagram + Facebook by the noon workflow).
  **TikTok** scheduled in Studio (`tiktok 04 2026-12-15T12`): checks "No issues found" both,
  content list shows Dec 15, 12:00 PM. **Fault:** after the Schedule click the page stayed on the
  filled upload form and going to the content page raised a "leave page?" dialog, yet the post
  WAS scheduled: dismiss, check the content list in the other tab before clicking again (never
  re-click Schedule blindly), then close the stale upload tab. (Stopping `tiktok-serve` with
  `pkill -f`/`pgrep -f` on its name also matches the calling shell: kill the server's own PID.)

- **2026-12-13: Christmas-tree marble demo** (user idea: "a marble that drops down around a
  Christmas tree in a circle and hits the branches and that makes the notes … extremely high
  definition tree, where the branches move down and it looks like a completely real ball").
  `marble/xmastree/make_song.py jingle` → `jingle_notes.json` + `jingle.wav` ("Jingle Bells"
  chorus line 1, public domain, 120 bpm, celesta + soft glock an octave up, fluidsynth).
  `marble/xmastree/build_tree.py <out.blend> jingle_notes.json`: Poly Haven `fir_sapling_medium`
  (CC0, 4k, in `~/models/ph/fir_sapling_medium/`; variant **b** has clear branch tiers) scaled to
  2.1 m in the dusk Christmas room. Landing spots: ray cast down onto the tree (BVH), skipping
  hits on transparent parts of the needle cards (twig alpha texture sampled at the hit's UV; the
  asset stores UVs as a FLOAT_VECTOR corner attribute "UVMap", not a UV layer), outer part of the
  branches first, a 6-ray footprint check for the 4 cm marble. Ballistic arcs between landings at
  G = 4.5 m/s² (real gravity turns 0.5-1 s gaps into metre-high hops), 3-frame contact riding the
  branch down; each landing = a Warp modifier (radius 0.16 m, smooth) whose target empty dips
  2.8 cm and rings out (overshoot 38 %, 16 %, 6 %, ~0.9 s). Glass marble with a red/white
  candy-cane swirl (slightly self-lit), rolling spin from its travel; 320 fairy lights + 34
  ornaments on the outer foliage away from the path, gold star; follow camera 50 mm f/2.8
  outside the foliage (+ a soft light riding with it). **Faults:** a clear marble read as a black
  ball in the dark room (fixed by the swirl + camera light); landings near the trunk hid the
  marble behind outer branches; a big flat emissive star blew out. Half-res 48 spp stills ~14 s each.
- **2026-12-13 evening: user rejected the tree demo** ("pretty shit … the tree is like tiny and
  the branches get hit, I think … it just all looks bad"). What went wrong, from the contact sheet:
  (1) `fir_sapling` is a **sapling**: thin, see-through, Charlie-Brown-tree, never reads as a
  Christmas tree; (2) the follow camera is so close the frame is random greenery, so you never see
  the tree or the spiral; (3) the hits don't read: a small ball floating in front of needles, a
  dip you can barely see, nothing lights up or moves clearly on the note; (4) flat white star.
  Lessons for any retry: a **full, dense, cone-shaped** tree that fills the frame; a camera wide
  enough to see the tree and the path at once; every note needs a **visible cause** (something the
  ball strikes that swings/flashes), not a soft needle dip.
- **2026-12-13: tree v2 ("Christmas-tree bells"), user: "Yeah, I think you should rebuild it."**
  `marble/xmastree/make_song.py jingle2` → chorus line 1 + the closing line ("… one-horse open
  sleigh", G G F D C, ends on the home note), 120 bpm, 2 s lead-in, 26 notes; the 4-beat "way"
  (a 2 s gap = a 2 m hop) gets one soft re-strike of the same E halfway (velocity 62), so the
  longest gap is 1 s. `marble/xmastree/build_tree.py <out.blend> jingle2_notes.json` (rewritten):
  * tree built in code, no asset: 23 whorl tiers (+ half tiers), ~210 branches, side shoots and
    twigs, **~820 k real 3D needles** instanced by a geometry-nodes group (a point cloud with
    `rot`/`scl`/`fresh` attributes → Instance on Points of one needle mesh; the shader reads
    `fresh` with an INSTANCER Attribute node for lighter new growth at the tips), every shoot
    trimmed to a cone 1.56 m wide (`r_env`), 2.1 m + star. Builds in ~20 s (CPU only).
  * 26 gold bells (lathed classic profile, clapper, red velvet bow + ribbon) on dedicated bell
    branches in a 2-turn spiral, spaced by the note gaps (>= 10.5 cm). On a hit: the bell swings
    (2.4 Hz, decays 0.75 s), its branch springs (2.8 Hz), the bell flares (emission via an OBJECT
    `glow` prop) with a point light that lights the needles around it, then stays softly lit.
  * ball: glass + candy-cane swirl, 3.2 cm; sits on a faceted 3D gold star, teeters off, bounces
    bell to bell (G 2.6, paths follow the tree's circle, not straight chords), ends in an open
    gift box. 480 fairy lights, 34 ornaments, red velvet skirt with fur rim, 7 gifts, HDRI
    `christmas_photo_studio_01` turned so its fireplace sits behind the tree in the final wide.
  * camera: opens on the star + ball, follows 0.8 m outside the ball, a little ahead (next
    bells in view), ends pulling back to the whole lit tree (f/6).
  * built-in checks (printed): ball vs bows (> 3 cm), vs bells it isn't striking (> 1.6 cm),
    vs the cone. **Faults fixed:** 4 cm ribbons let the ball graze bows (now 6.2 cm); the drop
    from the star came in over bow 0 (now moves out first, then down beside it); straight
    chords between bells cut 5 cm into the foliage (now arcs around the tree).
  * **Stills round 1 → fixes** (`marble/xmastree/stills.py <out> <pct> <spp> <frames>`, half res
    64 spp ~12 s each): bare stick between top tier and star + sparse top third (now foliage to
    2.16 m, tiers 7.5 → 4.3 cm apart near the top, 5+ branches per tier, upper branches angled
    up, needles up the leader + a crown of up-swept shoots: 1.05 M needles); struck bells blew out
    white (bell emission x7 → x1.6, rest glow 0.22); pale paper-looking star (deeper gold
    0.80/0.46/0.12, rough 0.18, emission 0.6); a bright white stair wall of the HDRI behind the
    tree (camera rays see the HDRI x (0.42, 0.33, 0.25), lighting unchanged); salmon skirt (now a
    red/black buffalo plaid like the room's rug, fur rim dimmed); the floor's hard far edge made
    a "table" (floor fades to transparent 1.9-3.2 m from the tree); flat gift colours (printed
    papers: gold dots, pin stripes, candy stripes); pink bows (deeper red, less sheen).
  * Full res 1440x2560 at 160 spp: **~30 s/frame** → 1200 frames ≈ 9-10 h (overnight job).
  * 2026-12-13 19:23: six stills in Downloads ("XMAS TREE BELLS - stills for approval.jpg");
    waiting for the user's OK before the video render (new-template rule).
  * **User OK 2026-12-13 ~19:55** ("should we prepare to do the … bells render overnight").
    Final render started 19:59 with `marble/render_job.sh` (blend
    Temp\xmastree2\tree2.blend, 1200 frames → Temp\tree_bells_frames, audio
    `marble/xmastree/jingle2.wav`) → Downloads "XMAS TREE BELLS FINAL.mp4".
  * **Rendered 2026-12-14 05:36** (9 h 37 min, ~29 s/frame on the RTX at BelowNormal priority,
    6 CPU threads). Checked: 1200 frames, 20.0 s, 1440x2560 60 fps, audio ends at -78 dB, max
    frame-to-frame luma step 2.8 (no flicker), full-res crops sharp (needles, strike glow, landing
    in the gift), whole arc reads on a 1 fps contact sheet (star → bells → gift → wide).
    Copies: Downloads "XMAS TREE BELLS FINAL.mp4" and `marble/xmastree/tree_bells_final.mp4`
    (git-ignored). **Its master averages 43 Mbps: re-encode under the 25 Mbps peak cap before
    posting** (Posting defaults below). Frames and stills folders deleted after the check;
    `Temp\xmastree2\tree2.blend` kept for a re-render.
  * **User approved 2026-12-14** ("I like the Xmas Tree Bells Final"). `reels/05`: re-encoded
    `-crf 16 -maxrate 22M -bufsize 11M` (52 MB, peak 23.9 Mbps), cover = 7.0 s (a bell glowing on
    the strike), caption "guess the song 🎄", not_before **Dec 16 12:00** (Instagram + Facebook).
    **TikTok: NOT scheduled as far as Studio shows; check on Dec 15, before Dec 16 noon.** Four
    attempts on Dec 14 (21:13, 21:22, 23:07) for Dec 16 12:00, both checks clear (attempt 2: only
    the content check; the music switch was off). The server answers 200 with a project id
    (`/tiktok/web/project/post/v1/`, "Video published"), but the post never appears in the content
    list, its search or the profile, while 16 Soft Spots posts scheduled the same hour appeared at
    once. A 4th try at 23:13 with a smaller encode (34 MB) gave the same: `status_code 0`, item id
    7719425241100913933 with the right `schedule_time`, but opening that id says 10204 "item
    doesn't exist" (Carol, scheduled Dec 13, opens fine). So not the file size; no violation notice
    on the account. Probably a limit on this new account (4 posts old). **Look first:** if copies turn up
    late, keep one and delete the rest (otherwise up to 3 identical posts at noon). If none: try once
    more after Carol posts (Dec 15 noon), else "Post now" at noon on Dec 16.
  - **Dec 15, 09:30-09:40 (owner: "start trying to cue them on TikTok again"):** content list showed no
    late copies of 05. Scheduled 05 for Dec 15 16:00 and 06 ("every bounce, it doubles", never uploaded
    before) for Dec 15 20:00: both checks clear, guard OK, Schedule clicked, both vanished from the
    content list (checked after 20 s + reload). Since a brand-new video vanished too, it is not the tree
    video. Working theory: the new account holds **one pending scheduled post at a time** (Carol, Dec 15
    noon, is pending and stays). Test: schedule one right after Carol posts; if that sticks, schedule one
    at a time; if not, use "Post now" at each slot. Instagram/Facebook: 05 moved to Dec 15 16:00, 06 to
    Dec 15 20:00 (account now posts 12:00, 16:00, 20:00).
  - **Dec 15, 12:18-12:22:** Confirmed Reel 04 (Carol of the Bells) went LIVE on all 3 platforms (IG
    `Dg-1oIDNh6M`, FB `1085076901274037`, TikTok `7719005453589515534`); backfilled TikTok links for
    `02`/`03`/`04` in `88chimes/state.json` and removed posted Downloads copy. Tested scheduling ONLY
    Reel 05 for Dec 15 16:00 with ZERO pending scheduled posts — both checks clear, Schedule clicked,
    still vanished after 10 s + reload! Rules out 1-pending-post theory (likely 1-scheduled-post/day
    or new-account scheduling cap). Plan: use **"Post now"** on TikTok at 16:00 (`05`) and 20:00 (`06`).
  - **Dec 15, 16:00–22:50 — TikTok Studio web root cause & PERMANENT FIX via Buffer Free:**
    - **Root cause (proven):** Even `"Post now"` on TikTok Studio desktop web (including in a clean
      Chrome Incognito window with zero extensions) silently drops `@88chimes` uploads: `POST
      /tiktok/web/project/post/v1/` returns `status_code: 0, project_status: 1, item_id`, then
      TikTok's async web backend deletes that `item_id` ~2 s later (`"Video currently unavailable"`).
      Meanwhile a 3 s private test video uploaded from the owner's phone app appeared instantly in
      Studio, and System Notifications showed zero strikes/restrictions — proving `@88chimes` is
      healthy and ONLY TikTok's desktop web uploader is dropping posts for this account.
    - **Permanent fix — Buffer Free (Official TikTok Content Posting API, `video.publish`):**
      Connected `@88chimes` TikTok via OAuth inside Buffer Free (login & exact channel URL in
      `HANDOFF.private.md`; channel id `6b222fcdb77058c040e11d87`). Free tier gives **unlimited
      monthly posts**, **10 rolling scheduled posts** per channel, up to 3 channels, zero credit
      card. Custom Buffer Posting Schedule set to **Every Day `12:00 PM`, `04:00 PM`, `08:00 PM`
      (America/Los_Angeles)** to match `account.json`.
    - **Verified live results (12/12 clean):** Published **Reel 05** (`7719787318504115469`, public
      `Everyone`) and **Reel 06** (`7719788497707552014`, public `Everyone`) via Buffer (both links
      recorded in `88chimes/state.json`), and filled all **10 / 10** rolling Buffer queue slots with
      **Reels 07–16** (`Dec 16 12:00 PM` through `Dec 19 12:00 PM` PT), matching IG & FB slot-for-slot.
    - **Repeatable Buffer upload recipe (and faults fixed):**
      - *Fault 1:* Browser MCP `upload <local_path>` fails on Buffer's TUS uploader (`"the upload
        service reported video and the upload is unsupported"`) because Playwright sends an empty
        MIME type (`filetype` missing from `upload-metadata`).
      - *Fault 2:* `fetch('http://localhost:8765/...')` from `https://publish.buffer.com` times out
        due to browser mixed-content / Private Network Access blocking.
      - *Working method:* After `88chimes/reels/NN/reel.mp4` is pushed to `main`, inside the Buffer
        composer on `publish.buffer.com`, fetch directly from GitHub raw (`HTTPS`, `CORS *`):
        `https://raw.githubusercontent.com/BraydenRic/ReelStudio/main/88chimes/reels/NN/reel.mp4`,
        wrap the blob in `new File([blob], 'reelNN.mp4', { type: 'video/mp4' })`, attach via
        `DataTransfer` to `document.querySelector('input[type=file]')` and dispatch `change`, fill
        caption from `caption.txt`, wait for `Schedule Post` to enable, and click `Schedule Post`
        (default `Next Available` fills the next `12:00 / 16:00 / 20:00 PT` slot automatically).
        Native `1440x2560 @ 60 fps` masters upload and publish cleanly once `{ type: 'video/mp4' }`
        is explicitly set.
    - **Next Buffer top-up:** As Reels `07–16` publish (starting Dec 16–18), top up Buffer with
      **Reels 17–28** (`Dec 19 16:00` through `Dec 23 12:00 PT`).

- **2026-12-15: Elevated-2.5D Studio style & queue stacked through Dec 23 (Reels 07–28):**
  - **Reels 06–22** queued from owner-approved overnight 3D Cycles lab renders (`double`, `bell` v2,
    `shatter`, `gravity`, `race`, `grow`, `magnet`, `escape`, `sides`, `infect`, `moonlight`,
    `domino`, `laser`, `canon`, `survive`, `orbit`, `wave`; Dec 15 20:00 through Dec 21 12:00 PT).
  - **Direction upgrade (owner feedback Dec 15):** longer builds (~20–35 s) for watch time, cleaner
    minimal HUD, sharper psychological hooks, and a more professional studio aesthetic. Built the
    **Elevated-2.5D Studio Kit** (`88chimes/lab/elevated_2d_kit.py`, `elevated_hud.py`,
    `lookdev_2d_themes.py`) with 3 owner-approved studio themes (`travertine_studio`,
    `midnight_jewel`, `obsidian_gold` — 4th theme skipped).
  - **Reels 23–28** approved, QA'd, and queued (`Dec 21 16:00` through `Dec 23 12:00 PT`):
    - `23`: Moonlight Sonata v2 — longer 3D crystal harp (`guess the song 🌙`, `Dec 21 16:00`)
    - `24`: Sword vs Spear Duel (`weapon_duel_2d`, `who did you pick? ⚔️`, `Dec 21 20:00`)
    - `25`: Growing Ball Gap Trap (`grow_2d`, `wait for the last second 👀`, `Dec 22 12:00`)
    - `26`: Red Grows vs Blue Shrinks (`twins_2d`, `red or blue? 🔴🔵`, `Dec 22 16:00`)
    - `27`: Battle Axe vs Twin Daggers 1-HP Clutch (`axe_vs_daggers_2d`, `axe or daggers? ⚔️`, `Dec 22 20:00`)
    - `28`: 1 Red vs 60 Blue Infection (`infect_2d`, `can 1 blue survive? 🔴🔵`, `Dec 23 12:00`)
  - **Fault fixed:** On dark `obsidian_gold`, low-roughness metallic blades (`r_range=(0.09, 0.16)`)
    mirrored the dark ceiling and read nearly black; switching to satin-brushed roughness
    (`0.22–0.34`) + brighter metal albedo fixed readability cleanly.
  - **Ready to render next (staged in `88chimes/lab/`):** Batch 2 concepts `double_2d`, `sync_2d`,
    `laser_2d` (all sim + audio + hero stills verified), plus Batch 1 prototypes `race_2d`,
    `turf_war_2d`, `escape_2d`, `survive_2d`, `dvd_2d`.
  - **Dropped experiment (Dec 15):** A separate History documentary pilot (`history_pilot/`) was
    prototyped and rejected by the owner as not strong enough; removed cleanly from the repo and
    local folders.

## Posting defaults

- Clean video, no burned-in text; hook in the caption ("guess the song").
- First Reel: `marble/snowman-inst3/snowman_final_plain.mp4` (approved
  2026-12-12), cover = frame 780 (`marble/snowman-inst3/snowman_cover.jpg`).
- Before upload, re-encode `reel.mp4` under Instagram's 25 Mbps peak cap
  (`-maxrate 22M -bufsize 11M`, AAC 48 kHz; `reelpost/README.md` → Video
  quality): the crf-16 master averages 11.4 Mbps but its peaks are not capped.

## Ideas for more templates (user asked for other Blender formats, 2026-12-12)

- **Direction change (user, 2026-12-14):** marble videos aren't getting results yet; test simpler
  rule-based satisfying formats planned around why people stay and send. Marble races were the
  weakest format found, so that plan is dropped. Numbers and concepts: `docs/satisfying-research.md`.

- **User idea: a fantasy knight** (armor, a field, a castle behind; "make it
  unique"). Assessment: a still or slow-orbit cinematic knight (cape + grass
  in wind, fog, castle) is doable with CC0 Poly Haven assets and a licensed
  knight model; a walking/fighting knight is the hard part (character
  animation looks game-like). Motion-heavy knight Reels are likely AI video
  (Flow/Veo) and fit the Flow accounts better. Asked the user for an example
  account to check which it is. 88chimes twist offered: a tiny knight +
  castle inside a glass snow globe, slow orbit, falling snow, music box.
- Blender-only strengths (AI video can't do these reliably): exact music
  sync, real physics, perfect loops, stable geometry. Candidate formats:
  music machines (balls/hammers/gears play a song), chain reactions synced
  to music, satisfying physics (soft-body squish, slow-motion glass, sand
  cutting, paint pour), tiny perfect worlds (miniature scene in a glass orb).
- **Research (2026-12-12, user: "look and find the knight accounts for
  yourself"):** the fantasy-knight Reels are AI video. @knightversehqx
  (TikTok, 42.7K followers, 943K likes, 342 videos, "cinematic dark fantasy"
  POV series; posts in the trend credit Seedance 2.0), @pyros.ai (Kling AI
  referral in bio). Real Blender knight scenes are one-off artist clips.
  → Knights belong on a Flow (Veo) account, not 88chimes.
- Viral Blender on TikTok = satisfying physics (soft-body/jelly/rubber,
  cloth, loops, "cooking"; @3dblender_bmss clip 534K likes, @blendy3d).
  No music-machine account at our quality found: an opening for 88chimes.
- **User likes the music machine idea** ("I don't exactly know how we would
  execute that"). Method: reuse the marble pipeline (Hooktheory notes →
  arrangement.mid → mix_hits.py audio → per-note hit times) and keyframe the
  machine parts analytically to land on each note (no physics randomness).
  MIDI-to-Blender references: animidi (github heinz-sander/animidi), MIDI
  Keyframes add-on (BlenderNation 2024-10). Proposed order: 1) giant music
  box macro (pinned cylinder plucks the comb on every note; reuses the kit's
  music-box mechanism), 2) ball launcher (calculated arcs onto bars),
  3) chime tower (hammers on hanging chimes). Genre only; don't copy
  Animusic's specific designs. New template → stills first, user OK before
  any full render.
- **User's music box concept (2026-12-12, approved direction):** start
  OUTSIDE the box in a beautiful old-fashioned room, the melody muffled; the
  camera pushes in through the lid and the sound opens up clearly as we see
  all the mechanisms (pinned cylinder plucking the comb, gears, governor
  fan). Muffled → clear = an audio low-pass opening over the push-in (post,
  no re-render). User also likes the ball launcher (second machine).
  Next: stills (room shot, push-in, macro inside) for the user's OK; song
  asked (Pompeii vs a classic music-box tune).
- **AI video note (user: "Seedance is better than Flow"):** Seedance 2.0
  beats Veo 3.1 on most 2026 boards, but Flow's **Omni Flash** (we use Omni
  1.2 Flash) was #1 in Artificial Analysis Aug 2026 (Seedance 2.0 third;
  Pixazo: statistical tie). Seedance's edge: character consistency across
  shots and action. For a knight account: test Omni first.
- Song for the music box (2026-12-12): user wants "extremely nostalgic",
  unsure Pompeii fits (likes Pompeii). Proposed: Pompeii stays on the marble
  template; music box candidates: Minecraft "Sweden"/"Wet Hands" (C418,
  recommended), "Once Upon a December" (literally a music box song),
  "Married Life" (Up), "Hedwig's Theme". Waiting for the user's pick. No
  Seedance subscription (user: "ideally not").
- **Music-box previews for the user's ear (2026-12-12):**
  `marble/musicbox/preview_songs.py` (Hooktheory JSON, old + new formats,
  key changes; melody centred by octaves on ~G5, a root/fifth bass folded
  into A2-B3; GM Music Box from MuseScore_General.sf2; -16 LUFS).
  TheoryTab ids: Sweden `Ag-QwDBwagl`, Wet Hands `ROmNeQwQoNw`, Once Upon a
  December `AgQblYkAExy` (new format). Hedwig's Theme `NgqQrKBlEgr` is a
  repetitive later section, not the famous opening: dropped. "Married
  Life" has no TheoryTab at /michael-giacchino/married-life (404).
  Faults: first render put the bass in the melody's octave (tonic-12 + up
  to a 7th + fifth) → folded into A2-B3. Downloads: "MUSIC BOX 1-3 …mp3"
  (temporary; delete after the pick).
- **Richer arrangement (user: "adding some different sounding notes … or
  additional notes", 2026-12-12):** `preview_songs.py --rich [--bells]`, like
  a large antique box instead of an 18-note one: a chord tone 3-9 semitones
  under long melody notes, fading re-strikes every half beat on notes ≥1.5
  beats (a comb can't sustain), broken chords (fifth-root-third-root) in
  eighths under the tune, one per beat for fast songs (≥110 bpm, December's
  waltz), none when the tune already carries its own (Wet Hands, >1.2 notes
  per beat). `--bells`: GM Tinkle Bell on each bar's first chord, standing in
  for antique "bells in sight" (visible bells struck by bee-shaped hammers),
  a mechanism to show in the macro shot if the user likes it. Downloads
  "MUSIC BOX 1b/1c/2b/3b …" for the A/B.
- **Background / more instruments (user asked, 2026-12-12):** recommended a
  soft warm pad (yes) but no extra visible-less instruments: the concept's
  pull is that every sound comes from a pin you can see. `--pad` = GM Pad 2
  (warm) holding the chord; velocity 34 measured only 8.6 dB under the box,
  velocity 20 = 17.4 dB under (Snowman's pad: 20 dB). Plan for the video:
  room ambience in the opening shot (ticking clock, fireplace crackle, maybe
  rain) under the muffled box, the pad swelling a little as the camera
  enters. Downloads "MUSIC BOX 1d …".
- User couldn't hear the pad difference (intended: felt, not heard).
  Proposed working track: Sweden 1d (rich + bells + pad), waiting for the
  user's OK; before the final, A/B a real recorded music box (free licence)
  against the soundfont, then build the full soundtrack with the video.
- **Sweden backing measured (user: "too many instruments in the background
  with 1d?"):** everything but the melody was only 1.4 dB under Sweden's
  20-note tune (bells alone ~1 dB under). `--light`: broken chords half as
  often (quarters), repeats only on notes ≥2.5 beats, softer harmony/bells →
  backing 7.1 dB under. **Current final: 1e = `sweden --rich --light --bells
  --pad`** (Downloads "MUSIC BOX 1e - Sweden FINAL (lighter).mp3").
- User on 1e: "not that noticeable that it's a Minecraft song … some of the
  notes that are hitting faster". Cause: my broken chords + repeats; Sweden
  is slow and spacious. `--calm`: melody + soft bass + a rolled chord (40 ms
  apart) per chord change + a sixth/third under notes ≥2 beats, no fast
  notes, no bells, pad → backing 9.6 dB under. Downloads "MUSIC BOX 1f …".
- **DECIDED (user, 2026-12-13 ~00:05): the music box plays Sweden 1f**
  (`preview_songs.py sweden --calm --pad`): "I think this one might be the
  one … it sounds pretty good for me." Pompeii goes on the back burner ("we're
  hitting notes too quickly and there's too many notes"). No free recorded
  music box exists in VCSL (CC0; kalimbas/mbiras only), so the soundfont
  Music Box (the user's earlier pick "A") stays. Next: stills of the scene
  (old room → push-in → macro mechanism) for the user's OK.
- **Music box scene v1 (2026-12-13 ~00:50), stills shown:**
  `marble/musicbox/scene/build_scene.py -- <out.blend> sweden_notes.json`
  (notes from `preview_songs.py`, Sweden 1f, t incl. the 1-beat lead-in).
  Poly Haven CC0: combination_room 4k HDRI (Victorian wallpaper, curtains,
  window), gothic_coffee_table (top 0.559 m), mantel_clock_01 (skip `wdg_*`
  widget meshes; re-parent keeping the pose), brass_candleholders; scanned
  woods. Case 0.30×0.20×0.13 walnut + rosewood inlay, outer lid open 105°
  with velvet panel + brass rim, inner museum glass (IOR 1.12). Mechanism:
  brass cylinder r 21 mm × 152 mm turning front-up (θ=-ωt, tune on 82% of a
  turn, 14.9°/s), 44 teeth = **2 per pitch** (notes alternate; one per
  pitch looked like a chunky kalimba), lead weights under bass teeth, 60
  playing pins placed to reach their tooth tip at t + 540 "other tune" pins
  in the lanes between teeth (real multi-tune cylinders; the bare cylinder
  looked fake), governor fly 5 turns/s, spring barrel, great wheel. Tooth
  pluck: lift 2.2° over 6 frames, release at t, 3-step ring-out.
  Camera: room (1.28 m away, f/2.8) → push over the lid (f/5.6-8) → crosses
  the glass plane edge-on at 8.7 s where the pane is hidden → macro glide
  along the comb. Faults fixed on quick stills: push went into the front
  wall; macro above the glass and f/2 = all blur; blank white tune card;
  inner light blew out the cylinder (4 → 0.9 W); props outside the 9:16
  frame. **Macro DOF: f/11 at 9 cm kept ~2 mm sharp (full-res still was all
  blur); f/22 at ~10 cm focused ON the contact line works.** Full quality
  ~9 s/frame → 1383 frames ≈ 3.5 h.
- **User on stills v1: "not bad … wasn't really what I was expecting …
  looks like the box is floating … can we make it better?"** Floating: the
  table's 0.559 m is its carved rim; ray-cast tabletop = **0.5255 m** (box
  and props hovered 3.4 cm) → fixed. "Not expected": the macro was a flat,
  documentary close-up; the concept says GIANT → tested tiny-drone views
  inside the box (camtest.py: wide 16-24 mm lenses 1-5 cm from the parts).
  Best: C, low over the comb at 20 mm (teeth like steel beams, cylinder
  curving away, the room's wallpaper and the open lid towering above, glass
  hidden); E, straight down (graphic anatomy look). Stills v2 sent; asked
  the user which direction and what they pictured.
- **User: "the music box would open up and then we go inside … is there a
  way to show me in ~20 minutes before we spend the four hours?"** Added: lid
  closed in the room, opens 1.8-3.8 s; camera room → push → glass crossing
  (8.7 s) → tiny-drone glide low over the comb at 20 mm (9.8-16 s) → slow
  rise to the straight-down view (to 23 s). **Rough motion preview recipe:**
  `scene/preview_render.py` (34% res, 16 spp, adaptive 0.05, every 2nd
  frame, no motion blur) = 692 frames in 5 min; encode at 30 fps. Preview
  audio = Sweden 1f through three ffmpeg layers: lowpass 650 Hz ×2 while the
  lid is closed, lowpass 2.6 kHz while open outside, clear from 7.6-9.0 s
  (crossfades by `volume='if(...)':eval=frame`), 1.65 s fade at the end.
  Sent: Downloads "MUSIC BOX - ROUGH motion preview (low quality).mp4".
  Seen on its frames: the drone glide barely moves (7.5 cm in 6 s).
- User on preview 1: "the camera might move a bit too fast and too much".
  Preview 2: near-still room shot while the lid opens (tiny drift), ONE
  eased push (lens 50 → 42 → 30 → 22 spread over the push, glass crossed at
  9.2 s), then a slow drift along the comb to the end; the rise to the
  overhead view removed. Audio clear-up re-timed to 8.0-9.6 s. Downloads
  "MUSIC BOX - ROUGH preview 2 (calmer camera).mp4". To check at full
  quality before the final: the nearest comb teeth blur in the drone shot.
- **User: "the loudness of the song needs to change more based on our
  distance … more muffled at the start and then grow louder."** Now driven
  by the scene: `scene/export_listener.py` writes per-frame camera-to-
  mechanism distance + lid openness (`listener.csv`); `scene/distance_mix.py`
  applies -16 dB per decade of distance from the inside shot (0.095 m) and
  -5 dB while the lid is shut, plus a gliding low-pass (450 Hz shut; open:
  1.2 kHz at 1.1 m → 9 kHz at 0.12 m, log; none inside) made by crossfading
  12 zero-phase Butterworth copies. Measured: -22 dB / 450 Hz at the start,
  -7.5 dB / 4.2 kHz at 8 s, 0 dB clear from 10 s. Downloads "MUSIC BOX -
  ROUGH preview 3 (sound follows distance).mp4". Also fixed: drone camera
  raised to 2.9 cm over the comb at f/22 (whole comb sharp).
- User on preview 3: sound "a lot better" (distance mix approved);
  "the camera angle is a little bit mid". Angle tests (full quality,
  camtest.py, frame 841): R1 low hero at tabletop height (35 mm, 4.5 cm
  over the table: box towers, window glows behind), R2 three-quarter from
  the right, I1 overhead (graphic; Track To near-vertical tilts it
  diagonally), **I2 low along the comb from the +X end looking -X (22 mm,
  f/22): teeth like a runway to the pin cylinder, curtains + wallpaper
  behind = best "giant world" view.** Proposed R1 → crane up over the front
  edge → I2; waiting for the user's pick.
- User: "show me what that looks like in the rough preview". Path built:
  R1 low hero (0.95 m back, 4.5-6 cm over the table, 35 mm; at 0.62 m the
  box filled the width and the opening lid left the frame) → crane up (6.6
  s) and over the front edge (8.5 s) → glass plane at 9.6 s → I2 at 10.8 s
  (0.075, -0.022, z0+0.092 looking -X, 22 mm f/22) → slow 3 cm drift to the
  end. Listener re-exported; audio -21 dB/450 Hz at the start → clear
  inside. Downloads "MUSIC BOX - ROUGH preview 4 (low hero - crane - along
  the comb).mp4".
- User on preview 4: "pretty damn good, but … a glass reflective film …
  going through it looks a little bit weird … make it cleaner or remove
  it". **Inner glass lid removed** (pane + frame); muffling comes from the
  outer lid in the audio anyway. Full-quality check frames clean.
- **Final render started 2026-12-13 ~01:45:** `marble/render_frames.py` on
  `marble/musicbox/scene/musicbox_final.blend` (git-ignored, 160 MB, all
  assets packed) → `C:\Users\<you>\AppData\Local\Temp\musicbox_frames\`
  (resumable PNGs; pause = kill that blender.exe by PID, resume = same
  command). Then: `distance_mix.py sweden_musicbox_calm_pad.mp3 listener.csv
  audio.wav` → `encode_frames.sh <frames> audio.wav 60 out.mp4`.
- **Final render done 2026-12-13 03:23** (1383 frames, ~1 h 40 min, about
  4-7 s/frame on the GPU). The overnight queue mixed the distance audio and
  encoded it by itself at 03:24 → `marble/musicbox/scene/musicbox_sweden_final.mp4`
  (git-ignored; copy in Downloads "MUSIC BOX - Sweden FINAL.mp4"): 1440x2560 60 fps,
  23.05 s, 9.9 Mbps video, AAC 48k. Checks: contact sheet follows the approved
  path; full-res macro sharp, no noise; max luma step 2.7 (camera moves only).
  Loudness rises from about -49 dB RMS (lid shut, 450 Hz low-pass) to about -21 dB
  inside. `-shortest` drops the very last frame (audio a hair shorter): harmless.
  **Waiting for the user's check before posting.**
- **User idea (2026-12-13): "a hyper-realistic Minecraft jukebox … camera
  going through it … Minecraft background".** Declined: it recreates a
  specific game's designs/look (also a copyright-claim risk for the
  account). Offered an original take on the same idea: our own antique
  jukebox/music machine shown as a clean museum cutaway (gears, pin
  cylinder, combs, bellows, bells moving with the song) in an original
  cozy cabin at dusk. Asked: tonight's queued render = evening "Once Upon
  a December" music box (same approved scene) vs the cutaway (new build).
- Render plan (user asked parallel vs sequential): sequential queue on the
  one GPU (parallel halves each job's speed, risks VRAM, no time saved).
- Idea list given to the user (2026-12-13 ~01:30), all original: 1) evening
  "Once Upon a December" music box (same scene, candles, night window) for
  tonight's queue; 2) snow-globe music box (dive into a tiny winter
  village); 3) ballerina jewelry box (pirouette, then the gears under the
  mirror); 4) player piano (punched roll over the tracker bar, hammers on
  strings); 5) original cutaway jukebox; 6) more marble songs (Carol of the
  Bells, Last Christmas). Recommended 1 tonight, 2 next.

