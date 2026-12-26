# Growth plan: more video accounts

Decisions and reasoning for adding accounts. **Update as things are decided.**

## Decided (2026-12-07)

- **Add accounts one at a time, each with its own clearly different style**
  (concept, look, character, sound), not copies with a small change such as
  coat color. Record every style in the repo: its own folder with a
  PLAYBOOK (prompt formula, character, motion prompts, sound, cut times),
  like `endlessplace/`.
- **Perfect the image before animating.** Flow images cost 0 credits, so
  iterate freely (x4, rewrite the prompt, regenerate) and animate only final
  images. Routine clips go straight to 720p (3 credits a second); a 360p
  run (1 a second) is only worth it to try an untested kind of motion,
  since it's a separate generation, not a preview of the 720p clip.
- **Posting rate:** about 1 Reel a day per new account (2–3 at most).
  Steady beats volume.
- **Budget:** the user is willing to spend about $100 for one month on a
  bigger Google plan for more video credits (check the real plan, price and
  credit amount on Google's page before buying).

## Keeping a group of accounts safe

Meta looks for groups of accounts run together to spam: near-identical
posts across accounts, the same posting times, accounts liking or
commenting on each other. Penalties range from "not eligible to be
recommended" to disabled accounts. Each account must stand on its own
content; stagger posting times; no cross-engagement between our accounts.
Check each account's **Account Status** in Instagram settings now and then
for recommendation problems.

### Incident & hard rules (2026-12-16)

- **What happened:** On 2026-12-15 late night, 4 accounts in the same Meta
  Accounts Center were rebranded at once with **172 Reels bulk-deleted**
  (`feral.footwork` 53, `offbeat.zoo` 53, `past.the.hill` 57, `never.places` 9)
  plus 3 handle renames and 4 bio/avatar swaps. The next morning
  (`06:21–10:35 PT`), Meta's suspected-hijack protection split all 9 profiles
  into separate standalone Meta accounts, locked `@feral.footwork` and
  `@past.the.hill` (*"suspicious activity"*), put a security checkpoint on
  Facebook, and placed a 30-day messaging restriction (`"Prohibited Commercial
  Practices"`) on `@never.places` that spilled over to the owner's personal
  main account through the shared Accounts Center. Once the owner unlocked the
  accounts and submitted ID on `@never.places`, Meta **lifted the restriction
  in ~30 minutes**, confirming it was a false-positive hijack lock, not a real
  policy ban.
- **Root cause:** Bulk-wiping grids + renaming/rebranding multiple established
  accounts in one sitting looks identical to an account-takeover / flipping
  hack. Official API posting ran cleanly for 55+ days prior and was **not**
  the trigger.
- **Hard rules from 2026-12-16 onward:**
  1. **One standalone Meta account per Instagram account** (own password +
     recovery contact). Never link content accounts into the owner's personal
     Accounts Center, never bundle multiple content accounts into one shared
     Accounts Center, and never create fake personal Facebook profiles.
  2. **Prefer standalone `instagram_login` (`graph.instagram.com`)** for new
     accounts unless Facebook Page Reels are clearly worth linking to a Page.
  3. **Don't scrape Instagram while logged in** (keep Instagram web research
     logged out in a clean separate profile, light/slow to avoid home-IP `429`
     blocks). Browser MCP is fine for Google Flow and TikTok Studio.
  4. **Never bulk-delete posts or overnight-rebrand multiple established
     accounts in one sitting.** If pivoting a lane, start a clean account or
     archive gradually.

## Account ideas

1. **The Endless Place** (live setup, no posting yet): megastructure
   dreamcore, red-raincoat wanderer. See `endlessplace/PLAYBOOK.md`.
2. **"Turn your phone sideways / wear headphones"** (next candidate): dreamy,
   beautiful visuals, Christmas themes, set to a song like "Runaway" by
   Aurora (early work on the other PC's local branch `dreamy-style-wip`).
   Open question: a major-label song built into the video file risks a
   copyright mute or block; the Instagram API can't attach library music
   (Soft Spots found it silently ignored). Decide how the song gets on.

3. **Reference for a possible next account (user, 2026-12-07): Instagram
   @agiaayush.arts.** The user likes how strong its intros are and its
   vibrant colors, and thinks we can do some things better. Researched
   2026-12-07 with items 4–10: see `docs/style-library.md`.

4. **Another reference (user, 2026-12-07): Instagram @with_peace_46**:
   nostalgic content, using a popular song the user may want for one of our
   accounts later. Not researched yet: find the song's Instagram audio page,
   how many Reels use it, and whether it's a library track (risky to build
   into the file) or an "Original audio" re-upload (the method that works).

5. **Another style reference (user, 2026-12-07): Instagram @ai.shione_art.**
   Not researched yet.

6. **More style references (user, 2026-12-07), not researched yet:**
   @rank.sss, @voidseasonart, @sunt_mmr, @fatuiai, @lawsonthing,
   @arcane.16bit.
7. **@elite.scaleco: "insane" smooth transitions** the user would love in
   our videos. Idea to test: Flow's video **Frames** mode takes a Start *and*
   an End frame, so a clip from one world's last frame to the next world's
   first frame could make a seamless morph transition (costs a clip's credits).
   Now a full concept: `docs/blender-cinema/07-invisible-transitions.md` (2026-12-26).
8. **@endervibe.3567: the song in his shader-showcase Reels** (many images
   switching on the beat). Idea: a format of rapid image changes cut on a
   song's beats, which needs only images (free in Flow) and no video
   credits, like Soft Spots' cuts. Find the song's audio page first.

9. **@lawsonthing: insanely large, eerie cities** (user, 2026-12-07). Use it,
   with @dreamcode_films, as the reference for Endless Place Reels 09-10:
   a distant, extremely detailed city at impossible scale.
10. **@predmet_ai** (user, 2026-12-07): another reference, not researched.
11. **Idea for an account or series (user, 2026-12-07):** a character walks
    left to right while the **background behind them switches on every
    beat** of a song like @endervibe.3567's shader-switch songs. We already
    make a "walking in profile" shot for every Endless Place world, so a
    first version could reuse those, or keep one walking clip and swap
    backgrounds per beat.

12. **Idea for a future account (user, 2026-12-07): "crazy" design
    showcases**: AI-generated extreme architecture (impossible buildings,
    mega-mansions, cliff and treehouse homes), crazy cars (concept cars,
    hypercars, impossible vehicles) and crazy interiors (dream bedrooms,
    indoor waterfalls, aquarium living rooms). Not started; when it is:
    research the big accounts in each niche first (what their top Reels
    look like and which audio they use), pick one lane or a rotation, and
    give it its own folder + recipe like the others. Images are free in
    Flow, so a still-image or light-motion format would be cheap.
    **User, 2026-12-09: wants this next, as its own new account** ("AI
    insane buildings and cars … maybe an AI house tour"), after never.places
    and The Endless Place are scheduled through Dec 23. Format idea to test
    first: the **AI house tour** (walk-through, room after room on the
    beat, impossible features per room); research the big house-tour and
    supercar AI accounts before the first brief. The user creates the
    account (never linked to the personal Instagram).
    **First example images (2026-12-10, user: "lets focus on coming up with
    some interiors or crazy architecture or house tours … let me see some
    example images"):** 9 kept in `architecture/explore/2026-12-10-examples/`
    (aquarium living room, waterfall bedroom, glass-floor bedroom over clouds,
    redwood atrium with a spiral stair, underwater dome bedroom, sea-cave
    living room, cliff house with a pool waterfall, waterfall villa,
    treehouse mansion). Header that worked first try with Nano Banana 3:
    "Professional architectural photograph for a luxury real estate listing,
    vertical 9:16, wide-angle lens, natural light, real materials and
    textures, sharp, photorealistic, like a photo in Architectural Digest,
    not a 3D render, no people, no text." + one sentence per room. Prompts
    in `prompts.json`. **Fault:** after ~33 Nano Banana 3 prompts (x2) in one
    day Flow answered "You've reached your usage limit" (0 credits charged);
    the sea-stack house, mountain car garage and slide-into-pool prompts
    are still to run. Waiting for the user's pick of direction.
    **User, 2026-12-10:** "ultra realistic insane architecture"; unsure
    between one building/vehicle per Reel or all different things. My
    recommendation (given): **one building per Reel as a house tour**
    (outside → entrance → 3-4 rooms → the craziest feature), vehicles the
    same way later. **Example tour made:**
    `architecture/explore/2026-12-10-house-tour-waterfall-villa/` (outside,
    entrance bridge, living room behind the water curtain, bedroom, stone
    bathtub, pool deck). Method: make the outside first, rename it in Flow
    (`villa-ext`), then attach it as the ingredient for every room with
    "Use the reference image only for the house's materials (…), the jungle
    around it and its waterfall; this photo is taken in another part of the
    same house." The ingredient **drops off after every submit**: re-attach
    it each time (Add ingredients → search → click the option once; check
    one img in the prompt bar). Realism words that worked: "real estate
    listing photo of a real house … slight lens distortion … real materials
    with small imperfections (water stains, moss), lived-in, not glossy, not
    a 3D render … looks like a real photo of a real house that went viral" +
    lived-in props (open book, mug, crumpled throw, towel). Made with
    **Nano Banana Pro** because Nano Banana 3 hit its daily limit (Pro is
    still in the menu, "Leaving Dec 22", separate limit; outputs 768×1376,
    so upscale to 2K on download for real use). Redo in Nano Banana 3 if
    the user approves the format.
    **User, 2026-12-10, on animation:** "keep a completely still camera with
    just the scene animated cleanly" (no tilts or camera moves). So each
    clip is a locked-off tripod shot where only real motion moves (water,
    mist, leaves, curtains, ripples), cut on the beat between rooms. Song
    still open: research the big house-tour accounts' audio first.
    **User, 2026-12-10:** the moody waterfall-villa images "are amazing":
    keep that dark, misty, overcast look for the first template and find a
    song that fits it. "golden hour" (piano instrumental) is loved but only
    for a later, brighter golden-hour version of the format (not started).
    **First house-tour video (2026-12-10):** user shortlisted "snowfall"
    (Øneheart) or "Peace" (predmet_ai) from the saved sounds; both versions
    built in `architecture/tours/01-waterfall-villa/` with
    `python architecture/build_tour.py <tour.json>` (clips cut on the song's
    hits, song levelled to -16.5 LUFS, 0.4 s fade). snowfall: drop at
    11.935 s, then a deep hit every ~2.52 s (4 beats at 94 BPM) → **6 rooms,
    15.2 s** (cuts 14.454/16.974/19.505/22.036/24.555, end 27.098). Peace:
    hits 2.334/5.724/9.149 → **4 rooms, 10.7 s** (outside, living, bath,
    deck). Longest slot 3.43 s → **4 s clips** (Omni 1.2 Flash, Frames,
    720p, x1, 12 credits each, 72 for 6). Prompt: "Locked-off tripod shot:
    the camera does not move at all, no zoom, no pan, no drift." + only the
    natural motion + "The house, furniture and walls stay perfectly still
    and solid. Realistic, real-time speed …". **Result: zero measured camera
    drift in all 6 clips** (phase correlation first vs last frame); only
    water, mist, ferns move. Faults: Flow's 1080p upscale again returned
    the 720p for all 6 (requested and left running; swap in later if
    cached), so the previews use 720p upscaled with lanczos. Video settings
    had switched to Ingredients x2 (24 credits) after using a reference
    image: set Frames + x1 before generating. Waiting for the user's song
    pick.
    **User: snowfall is "a bit better"** (both good). **Fault the user
    caught: "flowing water indoors on the ground"** in the living room: my
    image prompt asked for "soft watery daylight rippling across the room",
    which drew caustic ripples on a shiny floor, and the video animated them
    as water. Fix (v2): new image with "a thick cream wool rug on a dry
    matte grey concrete floor … soft even grey daylight. Everything inside
    the room is completely dry: no water, puddles, reflections or light
    ripples on the floor, rug or furniture." + video prompt "Inside, the
    room is completely still and dry … no water, no reflections and no
    light ripples inside the room." Measured: floor motion 0.34 vs 4.16 in
    the window. **Rule for this account: water only outside the glass;
    never "rippling light", "wet" or "reflective" floors indoors.** The
    clip was made at **3 s (9 credits)**: snowfall's slots are 2.52 s +
    0.15 s offset. Flow quirks: the video settings jump back to Ingredients
    after any image made with a reference (set Frames again); clicking the
    Length slider jumped it to 8 s (fix with ArrowLeft until "3 Sec, 9
    credits"). The Peace build still uses the old living-room clip (3 s clip
    is too short for Peace's 3.39 s slot).

## Account 4: multi-theme, **never.places** (started 2026-12-07)

Name chosen by the user 2026-12-07: **never.places** (dreamt.places, then
nowhere.visions, which Instagram's sign-up refused). Its folder is
`neverplaces/` (status in `neverplaces/PLAYBOOK.md`).

The user's call (2026-12-07): the next account covers **a number of
different themes**, not one specific world like The Endless Place. It rotates
through documented styles (`docs/style-library.md`, research sweep of every
reference above done 2026-12-07). Remaining steps, in order:

1. ~~Name~~ **done: never.places.** Other handles that showed no Instagram
   profile on 2026-12-07 (the sign-up screen has the final word), kept for
   later accounts: `dreamt.places`, `places.you.dream`, `seen.in.dreams`, `the.dreaming.eye`,
   `otherworld.daily`, `the.wonder.reel`, `the.slow.wonder`,
   `the.calm.archive`, `seen.somewhere`, `worlds.for.you`, `tiny.infinite`,
   `lost.horizons.daily`, `the.vista.club`, `worlds.apart.daily`.
   Second batch, also free: `dreamt.worlds`, `lucid.places`,
   `the.lucid.place`, `never.places`, `neverplaces`,
   `faraway.frames`, `the.farthest.place`, `vivid.elsewhere`,
   `oneiric.worlds`, `halfdream.ai`, `wonder.ai.art`. The user found
   dreamt.places "decent but not the best". Advice given: leave "AI" out
   of the name. Instagram's AI label already discloses it, and the biggest
   references (rank.sss, voidseasonart, with_peace_46) don't use it.
   Taken: quiet.wonders, softer.worlds, slow.wonder, dream.atlas,
   elsewhere.daily, wonder.frames, daily.wonder, a.thousand.worlds and more.
2. Pick the first 3–4 styles and a song per style.
3. The user creates the Instagram account in the phone app (not linked to
   their personal Instagram), then a Facebook Page and a TikTok.
4. `<name>/account.json` + `reelpost` setup (`reelpost/README.md`, "Adding
   the next account"), Flow collection for it in "Content Studio".
5. Google plan upgrade for credits before daily posting.

## How songs get onto our Reels (checked 2026-12-07)

**User's decision (2026-12-07):** for future songs (e.g. the Hans Zimmer
pieces @lawsonthing attaches from Instagram's library), build the song into
the video file when the API can't attach it natively. Risk to check on the
first post with each new song: a label-fingerprinted track can be muted.


- Method (Soft Spots, The Endless Place): find the song's Instagram audio
  page (instagram.com/reels/audio/<id>/), download the file from the Graph
  API audio node's `download_url` (`softspots/publish.py` `song_preview`,
  `softspots/meta.py` `search_audio`), cut to its beats, and build it into
  the video file. Attaching it through the API's audio setting was silently
  ignored (posted as silent "Original audio").
- **Library tracks (2026-12-07):** the Graph API audio node refuses them
  ("does not exist … missing permissions") and `ig_audio` search only covers
  Meta's API catalog. The Instagram web audio page
  (instagram.com/reels/audio/<id>/) holds an `<audio>`/`<video>` element whose
  `src` is a plain progressive AAC file on cdninstagram.com: read it with
  Browser MCP (`document.querySelectorAll('audio,video')` → `.src`) and curl
  it. It's the track's ~30 s Reels clip, not the whole song. Original-audio
  re-uploads still come through the Graph API with `download_url`.
- To tell whether two uploads are the same song: compare log spectrograms
  with a lag search (re-uploads score ~0.7+, other songs ~0.2–0.4).
- Result: Soft Spots' "Let Go" (Ark Patrol, taken from an "original sound"
  re-upload) is **not muted**. Instagram labels it "Original audio ·
  softspots3" and groups it with 97 other Reels using the same audio.
  TikTok's music check says "No issues found" on every Soft Spots upload.
- A major-label song like Aurora's "Runaway" is more likely to be
  fingerprinted by the label, so it may be muted or blocked where "Let Go"
  wasn't. Use the same method with a popular "Original audio" re-upload of
  it, post one test Reel, and check it plays with sound (and has no
  copyright notice) before building a queue.

## Idea 13 (2026-12-10): Marvin Blend-style "marble music machine" Reels

User: "look at marvinblend … I sort of want to try to create videos like
this … I assume he uses Blender". **@marvinblend**: 675K followers, "3D
content creator" (Brazil), Reels at 23.3M / 12.7M / 7.4M / 4.2M / 4M views.
What they are (watched 2026-12-10 from the never.places login):
- **Blender** scenes: a glass marble rolls along thin metal tracks and
  bounces off glowing note blocks, chimes, piano keys, microphones; every
  hit plays one note, so the machine "plays" a famous melody or sound. One
  continuous camera follows the marble; soft studio light, white/lavender
  backgrounds, very clean.
- **Quiz framing** on top: "Guess the song in 1 note" (15 rounds with dots),
  "Top 5 sounds everyone has heard", "Backrooms or Dreamcore?" (songs
  from each side, vote). Comments play along ("15/15 you gave me
  nostalgia"). 30-61 s. Sponsored partner: "Play these songs on the Kartier
  Piano @dj_kartier".
- How it's made (standard technique): a MIDI file of the melody → note
  times → place one hit object per note along a path so the marble's arc
  reaches it exactly at that time (rigid-body sim or keyframed ballistic
  arcs) → render (Eevee/Cycles) → sound = the note samples at those hits.
  We could script all of it with Blender's Python API from a MIDI file.
- Open questions before building: install Blender on this PC (headless
  render from Python); melodies of famous songs are copyrighted
  compositions (his are "Original audio"), so start with public-domain or
  original melodies, or trending sounds used through Instagram's library.

**Update (2026-12-11, user by voice): @satisfy3dverse** ("Satisfye3DVerse"),
695K followers, 142 posts, "3D artist", bio links a piano-sample affiliate
(producersupply). Same genre as @marvinblend: a ball (often themed: emoji,
Doraemon) bounces down a scene of glossy objects on a soft pastel/grey
backdrop (glass bells, rubber ducks, coloured note blocks, curved rails,
chairs), every hit plays one note of a familiar melody; text is written into
the 3D scene ("Guess these nostalgic melodies", "like & follow",
"subscribe", the handle). ~29 s, 1080x1920, "Original audio". Story
highlight "How I make it" only links a Reel (no real how-to).
How these are made: Blender + a MIDI file. Ready-made Blender add-ons do
exactly this (found 2026-12-11):
- **Marble Studio Pro** (Qik3D, superhivemarket): MIDI in → looping course,
  one key per note, solver places keys so the marble's (keyframed, not
  simulated) arcs hit each on time; imports a same-named .wav/.mp3 aligned
  to the notes. **Free edition** (no song-length cap); Pro $99 adds your own
  models as keys (bells, drums), tracks, custom marble. Blender 4.2+. GPL.
- **Marble Music Ball** (Rafeh3D, $25, GPL, **Windows only**, Blender
  4.2-5.3): audio or MIDI in → marble run with bars, zigzag ladders, rails,
  hanging bell tubes, custom objects as bars, two-marble duet, MP4 render
  presets with sound.
- Others: MIDI Music Visualizer Pro ($14), Music Ball ($5, beats tapped by
  hand, no sound), MIDIAnimator / Pianimator (free MIDI → keyframes).
- Or our own script with Blender's Python API (mido for the MIDI, ballistic
  arcs between hit points, Eevee render on the RTX 4070 Ti Super, the note
  samples mixed by ffmpeg at the hit times): free and fully controllable.
This PC already has **Blender 4.5** (Windows). Plan if the user wants it:
try Marble Studio Pro Free with a public-domain melody first (one test),
then decide between Pro, Marble Music Ball, or our own script. Music rights:
famous melodies are copyrighted compositions; use public-domain/original
melodies or Instagram-library sounds.

**Update (2026-12-12, user): @73boxofficial**, "another unique really good
example". 1.8M followers, 496 posts, "Digital creator", YouTube @73box. Reels
studied (views from the Reels tab):
- 7.5M "Top Old Roblox Songs 🥺" (57 s; 767K likes, 163K shares), 6.1M
  "Melodies you couldn't escape from 2017-2020" (65 s), 5.8M "TOP PHONK
  Melodies You Can't Escape From EVERY ERA" (348 s, horizontal, links the
  full YouTube video), 5.1M "Songs you couldn't get out of your head from
  1999-2016" (62 s), 3.2M horizontal re-post of the Roblox one, 2.8M, 2.4M …
  Flop for contrast: 27.6K "Top Iconic Video Game Songs" (35 s, horizontal,
  3 days old). Typical spread 65K-7.5M; most 100K-1M.
- **Format:** a MEDLEY, not one song: 5-6 instantly recognisable melodies,
  ~10 s each, as a countdown (#5 → #1 with coloured round-counter dots) or
  "Guess with 1 note?" rounds, or "Sounds everyone has heard". New melody
  every ~10 s keeps attention; comments list the songs; nostalgia drives
  shares ("Roblox ❎ YouTube 2016 ✅").
- **Topics:** eras and childhood: old Roblox songs, "melodies you couldn't
  escape from <years>", core-memory songs, phonk, game themes.
- **Look:** photoreal studio set, not cartoon: bright white/grey wall, wooden
  shelves, dark slate slabs, copper/chrome blocks, coloured acrylic tiles,
  real instruments (saxophones, flutes, cymbals, chimes, music-box combs),
  holes in the wall the marble disappears into and comes out of, a red-white
  swirl marble, soft daylight and **shallow depth of field** (miniature /
  macro feel). Top-centre bold text with stroke. 1080x1920.
- **Audio:** "Original audio", melodies only (no vocals), credited "Audio
  from @dj_kartier" (a Kartier piano sponsor: "play these sounds in real life
  with the Kartier piano in my bio").
- **For us:** the instrument-swap engine already fits; change the format to a
  5-melody nostalgia countdown (~50-60 s), a photoreal bright studio look
  with depth of field, an instrument set per song, and the round counter.

**Tools for reverse-engineering reference Reels (looked into 2026-12-12, user
saw "REA-Video" on Instagram):**
- **rea-video** (github.com/JuneYaooo/rea-video, Apache-2.0, Python 3.10 +
  ffmpeg, Claude Code plugin or `pip install "rea-video[ocr] @ git+…"`): splits
  a local video into shots (HSV histogram + pixel difference), labels each shot
  (live action / AI video / 3D / screen capture …), contact sheets + first/last
  frames, captions → SRT/ASS, editing rhythm, and audio at beat/section level
  (BPM from onset autocorrelation, key, section changes, share of cuts on the
  beat, voice/music/effects split). Offline, no key needed; optional Gemini
  key for a vision model, otherwise the agent reviews uncertain shots itself.
  Downloads UVR MDX-Net / BandIt v2 separation models on first use. Does NOT
  do note-level music transcription or render anything.
- **claude-video `/watch`** (bradautomates): yt-dlp + ffmpeg frames + Whisper
  transcript for Claude to look at. Less useful here (we already pull frames
  and transcripts ourselves).
- Catch for both: they need the video FILE. Instagram serves Reels as
  streamed blobs and blocks repeated downloads; the user can save reference
  videos to Downloads (or use the creator's YouTube uploads).
- **Installed and tested 2026-12-12** (user: "go ahead, test it"): code read
  first (no telemetry; only downloads open models from GitHub/ModelScope;
  Gemini only if a key is set, we set none). Own venv:
  `python3 -m venv ~/reaenv && ~/reaenv/bin/pip install "/home/lm1/tools/rea-video[ocr]"`
  (repo cloned to `~/tools/rea-video`). Run:
  `~/reaenv/bin/rea-video decompose <video> -o <out> --lang en` (~25 s for a
  15 s Reel), then read `<out>/VIDEO.md`, `video/timeline.md`,
  `video/rhythm.md`, `video/sound.md`, `storyboard.jpg`.
- **Results on our own Reels (known answers):**
  - the.same.street 05 (beat cut, 22 stills): all 21 cuts found, every one
    within one frame (max 0.031 s); 21/22 shots correctly "still image +
    pan/zoom" (one mislabelled live action); 140 BPM, section change, 38% of
    cuts on a beat (true: ours follow melody notes, not the drum grid).
  - never.places 12 (4 AI clips): all 4 cuts exact to the frame; without a
    vision model the per-shot method labels are guesses (41-50%, one AI clip
    called live action) → the final "how was it made" call needs eyes
    (`rea-video review` + `apply-review`, Claude looks at the frames).
- **Verdict: useful** for reference Reels: a frame-exact cut list (copy a
  trend's timing into a template's `cuts`), a storyboard of every shot,
  tempo/sections/cut-on-beat %, voice/music stems, caption timing. Not a
  source of truth for AI-vs-3D-vs-real without the visual review. Still
  needs the video file (user saves references to Downloads).
- **Other video skills compared (2026-12-12, user: "don't just look at this
  one, look at a couple"; READMEs/SKILL.md read, not run):**
  - **simcraft `reverse-engineer-video`** (github.com/dotslashsimran/simcraft,
    MIT, Python + numpy + ffmpeg, optional OpenCV/tesseract/Whisper, no keys,
    no network calls in its scripts): cuts + dissolves, per-shot camera
    numbers (pan/tilt %/s, zoom, shake, push-in vs zoom from parallax), beats
    and whether cuts land on them (with the chance rate), on-screen text,
    contact sheet + timeline. The part rea-video lacks: **`compare.py`**
    renders our remake next to the reference (`--mode side|stack|blend`,
    stills at the same timestamps) so we can check a remake against a
    reference by eye, frame by frame. Best second tool for "copy a proven
    format" work (marble vs satisfy3dverse/73box, a template vs its trend).
    Cloned to `~/tools/simcraft` (scripts read: subprocess only for
    ffmpeg/tesseract). **Tested 2026-12-12 with the user's OK** ("if u think
    that can help us then go ahead"). No install needed; run it with the
    rea-video venv (has numpy + OpenCV):
    `S=~/tools/simcraft/skills/video/reverse-engineer-video/scripts`
    `~/reaenv/bin/python -I $S/analyze.py <video> -o <out>` (~5 s for a
    15 s Reel; writes breakdown.md/json, contact_sheet.jpg, shots_detail_*.jpg,
    timeline.png) and
    `~/reaenv/bin/python -I $S/compare.py <ref> <ours> -o cmp.mp4 --mode side|stack|blend|diff --stills cmp.jpg --breakdown <out>/breakdown.json`
    (~7 s). Results on known answers:
    - the.same.street 05: 21/21 cuts, mean error 0.020 s, worst 0.031 s (one
      frame, same as rea-video). Zoom measured 1.006 per 0.47 s shot and
      1.024 on the 2 s shots = our real settings (0.015/s, cap 0.025); it
      still labels them "static" (its threshold), so read the numbers, not
      the label. 85.7% of cuts within 50 ms of an onset vs 56.5% by chance
      (a fairer number than rea-video's 38% "on the beat": ours follow the
      melody, not the drum grid).
    - compare.py 05 vs 07 (same template, new content): 22 still pairs at
      each shot's middle, correct; side-by-side video correct.
    - Marble snowman instruments: one continuous shot (right), tempo 99 BPM
      with clarity 0.79 (half of the 198 eighth-note pulse; fine).
    Skipped without tesseract/Whisper (not needed for our music Reels).
    **Use:** when the user saves a reference Reel, run analyze on it, build
    ours, then `compare.py ref ours --mode stack` to check look, framing and
    timing side by side before showing the user.
  - **claude-watch** (alexlarcheveque, MIT, bash + yt-dlp + ffmpeg): `/watch`
    with hook / retention / library presets; dense frames in the first
    15-30 s. No audio or beat analysis; for our music-only Reels it is just a
    frame grabber with a hook prompt. Skip.
  - **claude-video `/watch`** (bradautomates, MIT): scene-change frames with
    dedupe, transcript; optional Gemini engine (needs a key) that hears the
    track. No beat analysis. Skip (we already pull frames).
  - **head-of-content `video-content-analyzer`** (bradautomates, MIT): sends
    the video to Gemini for hooks/structure; ships as a packaged .skill,
    macOS/Cowork, needs Gemini + Apify keys. Skip.
  - **Pick:** rea-video (installed) for the breakdown, plus simcraft's
    `compare.py` for remake-vs-reference checks. None of them transcribes
    notes or makes the video; they only measure.


## Idea 14 (user, 2026-12-10, by voice): insane cars / vehicles with "aura edits"

"crazy looking freaking cars that just look insane, or any cars, vehicles,
anything like that … with some aura edits around it." Same per-Reel idea as
the house tour (one vehicle per Reel: outside, interior, the crazy feature),
cut with an "aura" style edit (glow, flashes, beat-synced effects). Not
started; research the big AI car / aura-edit accounts first.

## Idea 15 (user, 2026-12-10, by voice): a new account for "uniform dreamcore"

**Started 2026-12-11: @the.same.street** (user's pick). Status and setup:
`samestreet/PLAYBOOK.md`.

"this is what I was looking for this entire time … we should even make just
another account and just focus it on exactly this style." The look: too
perfect, too clean, too uniform (giant trees in a dead-straight line,
identical houses in different pastel colours in a row, one flat green, deep
blue sky, round white clouds), recipe and the user's ratings in
`endlessplace/PLAYBOOK.md` ("Uniform dreamcore"), images in
`endlessplace/explore/2026-12-10-uniform-dreamcore/`. Song: The Endless
Place's "main". The user creates the account (never linked to the personal
Instagram). Not started; never.places' Dec 16-22 Reels come first.

Names checked 2026-12-11 (logged out: `curl` the profile page; Instagram
shows an `og:title` only for a real profile, TikTok's page carries
`statusCode":0` for a real account and `10221` for none; the sign-up form
has the final word). Free on both: `the.same.street` (recommended),
`pastel.nowhere`, `everything.matches`, `nowhere.suburb`,
`the.quiet.street`, `the.perfect.suburb`, `pastel.suburbia`,
`dream.suburbs`, `forever.suburb`, `the.pastel.street`, `same.houses`,
`the.matching.houses`, `too.clean.places`, `the.tidy.world`,
`too.perfect.places`. Taken on Instagram: `uniform.dreams`,
`perfect.nowhere`, `green.forever`, `pastel.dreamcore`; taken on TikTok:
`uniformcore`, `green.forever`, `pastel.dreamcore`. Leave "place(s)" out so
it doesn't read as a sibling of never.places / the.endless.place.

## Idea 16 (user, 2026-12-12, by voice): marble-music account + more Blender

- After the approved Snowman marble Reel (`marble/README.md`, "NEW SONG: the
  exact recipe"): "now all we need to do is set up the new Instagram account
  … just dedicated for this … I think this one could really go viral."
- Handles checked 2026-12-12. **TikTok** (logged-out page: `statusCode":0`
  = taken, `10221` = free): free = `the.tiny.orchestra`, `tiny.orchestra`,
  `the.marble.band`, `the.marble.orchestra`, `one.marble.orchestra`,
  `every.note.falls`, `the.falling.notes`, `the.marble.song`, `drop.a.note`,
  `note.by.marble`, `the.glass.marble`, `the.marble.choir`; taken =
  `marble.melodies`, `falling.notes`, `marble.tunes`; `marble.notes` 10222
  (unusable). **Instagram:** the logged-out `og:title` check stopped working
  (every profile page is now the same generic "Instagram" shell, even real
  accounts), so the phone app's sign-up screen is the only Instagram check.
- **User, 2026-12-12: not marble-specific.** "Sort of like how we have the
  different templates for our AI generated videos … a bunch of different
  templates for clean Blender satisfying videos … explore different genres and
  themes … in this account." So the account = satisfying Blender videos, many
  templates; marble music is template 1. Broad handles, TikTok check (method
  re-validated: a made-up handle → 10221, the.same.street → 0): free =
  `the.calm.machine`, `tiny.perfect.things`, `small.perfect.things`,
  `the.little.machines`, `the.quiet.machine`, `the.soft.machine`,
  `the.gentle.machine`, `the.glass.machine`, `the.velvet.machine`,
  `softly.rendered`, `the.clean.render`, `smooth.renders`, `pure.renders`,
  `rendered.calm`; taken = `the.render.room`, `render.room`, `oddly.perfect`,
  `the.perfect.loop`, `perfectly.rendered`, `clean.motion`, `polished.motion`,
  `the.satisfying.lab`, `in.perfect.time`, `perfectly.timed`,
  `the.clean.machine`, `oddly.calm`, `perfect.motion`, `the.smooth.lab`,
  `the.perfect.machine`.
- **User: "more satisfying themed" + "check Instagram as well, Instagram is
  our main platform" (2026-12-12).** Instagram check that works now: open
  `instagram.com/<handle>/` in Chrome (logged in) → a missing account shows
  "Sorry, this page isn't available." (calibrated on a made-up handle vs
  the.endless.place). The logged-out curl/og:title check no longer works.
  **Free on BOTH Instagram and TikTok:** `satisfying.little.things`,
  `oddly.satisfying.3d`, `strangely.satisfying.3d`, `satisfying.in.3d`,
  `so.satisfying.renders`, `soothing.renders`, `the.satisfying.machine`,
  `the.satisfying.drop`, `calm.and.satisfying`, `satisfy.your.eyes`. Taken on
  Instagram: `deeply.satisfying`, `the.satisfaction.lab`, `eye.satisfaction`,
  `the.satisfying.studio`. Taken on TikTok: `satisfying.renders`,
  `the.satisfying.loop`, `quietly.satisfying`, `purely.satisfying`,
  `just.satisfying`, `the.most.satisfying`, `very.satisfying.things`,
  `satisfying.machines`, `the.satisfying.world`, `perfectly.satisfying`
  (`satisfying.studio` 10222). The sign-up screen has the final word.
- User: "not really feeling any of these … maybe just like render something
  … I'm not sure actually" (2026-12-12). Third round, brand-style: **free on
  both:** `render.candy`, `candy.renders`, `eye.candy.3d`, `render.bliss`,
  `glossy.renders`, `gloss.and.glass`, `the.rendered.world`. Taken on
  Instagram: `render.dreams`, `polished.world`, `glass.and.gold`. Taken on
  TikTok: `rendered.daily`, `the.render.club`, `renderverse`, `glossverse`,
  `the.glossy.world`, `lumen.box`, `velvet.render`, `softrender`, `3d.candy`,
  `glossbox`, `render.cafe`, `rendered.dreams`, `tiny.renders`
  (`the.gloss.lab` 10202). Name still open.
- User picked the **made-up brand word** style ("like satisfy3dverse or
  73box … short and clean … be creative", 2026-12-12). Fourth round, **free on
  both:** `plink3d`, `soothbox`, `88orbs`, `lulla3d`, `glimmr3d`, `velvorb`,
  `7plinks`, `noteorb`, `zenbox3d`, `glassorb3d`. Taken on Instagram: `kloop`,
  `orbli`. Taken on TikTok: `glimmo`, `velluto`, `plinkbox`, `marblo`,
  `glimr`, `plinkverse`, `orbverse`, `mellowbox`, `noteverse`, `ploink`,
  `plinq`, `rendo`, `kalm3d`, `tinkbox`, `orbloop`, `glimbox`, `softorb`,
  `plinkly`, `dropli`, `glossmo`, `luminorb`, `orbello`, `plinkd`, `mellorb`,
  `orbsy`, `plonq`, `kloopy`, `plinko.3d`, `marbl3`, `luvorb` (`glossi`,
  `orbu`, `orbitly` 10222).
- User liked **88orbs** and **soothbox** best ("both pretty decent … any
  options along those lines?", 2026-12-12). Fifth round, **free on both:**
  `88chimes`, `88marbles`, `88plinks`, `88spheres`, `88bounces`, `64orbs`,
  `108orbs`, `soothorb`, `hushorb`, `lullorb`, `soothdrop`. Taken on
  Instagram: `12orbs`, `lullbox`, `drowsybox`. Taken on TikTok: `88drops`,
  `88notes`, `88glass`, `88tones`, `88loops`, `calmbox`, `hushbox`,
  `glowbox`, `easebox`, `blissbox`, `soothloop`, `hushloop`, `dreamybox`,
  `cozybox` (`88glow`, `88bells`, `quietbox`, `velvetbox` 10222).
- **User's pick (2026-12-12): `88chimes`** ("88 = the keys on a piano").
  Re-checked the same night: free on Instagram, TikTok and as a Facebook
  username, and no look-alikes (`88.chimes`, `88_chimes`, `the88chimes`) exist
  on either. Next: the user creates the Instagram in the phone app.
- Same setup as the.same.street (`samestreet/PLAYBOOK.md`): the user makes the
  Instagram in the phone app (never linked to the personal account), Claude
  makes the Facebook Page and sets name/picture via Accounts Center.
- **Later (user: "keep that in mind"):** Blender for other satisfying, clean,
  HD viral formats beyond the marble. Research when the marble account runs.

## Account review, 2026-12-13 evening (user: "look at all my accounts and analyze … what's successful … what we could do next")

How measured: Instagram likes/comments/followers through the Graph API (page tokens). **Views,
reach, watch time and shares are NOT readable**: the Meta app lacks `instagram_manage_insights`
(error #10) and `read_insights` (#200). Instagram views read off each account's Reels grid in
Chrome (logged in as 88chimes; tiles that failed to load show no number, and Instagram answered
429 after ~6 profile loads, so stop there). TikTok views from the public profile pages
(`[data-e2e=video-views]`). The scripture accounts' handles are not in the repo on purpose, so
they were not measured.

| Account (age) | IG followers | IG views per Reel (sample) | IG likes per Reel | TikTok |
|---|---|---|---|---|
| Soft Spots (16 Reels, Dec 4) | 2 | 134-158 | 0-8 | 0 followers, 5-102 views, 6 likes total |
| The Endless Place (7, Dec 7) | 2 | 137-143 | 4-11 | **19 followers**, 145-755 views |
| never.places (7, Dec 8) | 2 | 37, 126 | 0-14 | 0 followers, 22-109 views |
| **The Same Street** (4, Dec 11) | 3 | 552 (01), **1,155 (02)** | 29, **147**, 12, **171** | 2 followers, 96-218 views |
| 88chimes (2, Dec 12) | 0 | 240 (Snowman), 26 (Sweden, hours old) | 4, 1 | 1 follower, 209 / 91 |

Reading: ~130-160 views is Instagram's first test batch for a new account with no followers;
nothing has broken out of it except **the.same.street**: Reel 02 "pick one to live in forever"
had 147 likes on 1,155 views (**12.7 % like rate**, ~3-4x a normal Reel) and Reel 04 "who lives up
there?" 171 likes within a day. Likes do not turn into follows anywhere (0-3 followers) and there
are almost no comments: the posts get liked, not shared or followed.

Also found: **Instagram publishing broke for every account at ~20:40 PT Dec 13**: POST /media and
even GET content_publishing_limit answer code 1 "An unknown error has occurred" for samestreet,
88chimes and softspots, while profile and Page reads still work; metastatus.com showed Graph API
fine but Ads Manager "High disruptions". the.same.street 05 (18:00 slot) failed twice; the
workflow retries every 30 min and may still fill a slot up to 24 h late.

## Decisions after the review (user, 2026-12-13 ~21:45, by voice)

- **Sendable Reels are the direction.** User idea: choices made *with a friend* so viewers send
  them: "you're stranded on an island with your friend, choose this", "pick a superpower with
  your friend", animated versions of Soft Spots' "where are you ___ing the hardest". Matches the
  data: the only Reels shared (the.same.street 02/04) open with a question to the viewer, and
  Instagram ranks reach to non-followers mostly on sends per reach.
- **Combine with dreamcore** (user: "that dream core aesthetic … gets the most views, so we can
  combine something like that with more sendable reels").
- **Soft Spots gets reworked** into the new animated, friend-sendable format (images first, then
  the user's OK, as for any new template). Queue question pending: keep the old queue running
  until the first new Reels are approved, then each new one replaces the next old one (Claude's
  recommendation: no empty days, the old ones stay as a back-up).
- **88chimes:** keep the photoreal marble songs ("extremely unique", e.g. the Christmas tree
  bells) AND add **coloured marble races** (user: "who's gonna win? … extremely satisfying … if
  we can get that perfected, extremely clean"): a clean, physics-true race with a reveal,
  "comment which colour wins".
- **Budget:** user moved to the 20x Claude plan and a Google plan with ~25,000 Flow credits:
  "don't let the tokens be a limiting factor", but still don't waste credits. Not upgrading the
  Gemini $200 plan blindly: prove a format first.

## The Same Street is the one that works (numbers 2026-12-14, Instagram)

| Reel | views | likes | shares | saves | what |
|---|---|---|---|---|---|
| 04 | 1,580 | 174 | 16 | 7 | house on a grass pillar (animated) |
| 07 | 1,320 | 153 | 1 | 18 | cloud pouring into a pool (beat-cut), **2 h 20 min after posting** |
| 02 | 1,186 | 150 | 7 | 4 | house on a grass pillar (beat-cut) |
| 01 / 05 | 553 / 423 | 30 / 77 | 0 / 1 | 1 / 6 | giant moon over the street at night |
| 06 | 252 | 27 | 0 | 3 | cloud washing lines |
| 03 | 138 | 13 | 0 | 1 | tiled pool interior |

Every other account sits at ~100-165 views a Reel. The three Reels over 1,000 share one picture:
**bright blue sky, white clouds, green grass and ONE impossible object in the middle, in
daylight.** Night moons are second, the indoor pool last. Seven Reels is a small sample, so
treat it as a strong hint: make more of that exact cover, and test it on other accounts. The new
Soft Spots best-friend Reels use this look.

## Idea bank additions (user, 2026-12-16)

- **Tiny Underdog → Giant Armored Protector Beat-Drop ("Aura Reveal"):**
  - *Concept (user spotted viral IG Reel, 2026-12-16):* A tiny baby kitten holding a tiny sword stands bravely in front of a massive towering dragon with tense/building "aura" music in the background — and right on the beat drop, a colossal armored knight-cat carrying a huge greatsword steps up behind the kitten to back it up.
  - *Why it works:* Instant 1-second visual contrast (cute/tiny vs. colossal monster), built-in curiosity gap ("what happens to the little cat?"), massive emotional payoff + chills right on the beat drop, and huge "send to your big bro / duo / gym partner" shareability.
  - *Variations to test (future standalone account or epic fantasy/aura format):* Baby duckling vs. hydra → giant armored war-goose; tiny puppy vs. shadow giant → colossal armored wolf knight; tiny frog vs. leviathan → towering samurai toad. Flow `Omni 1.2 Flash` 9:16 720p + Real-ESRGAN `1440×2560` + RIFE lock to the beat drop.
  - *Recommended Aura Audio (owner tip, 2026-12-16):* **`LONOWN & riserayss – "worry" (Slowed)`**, saved in `neverplaces/sounds/36-worry-slowed-lonown-riserayss.m4a`.


