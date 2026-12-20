# Marble music (test, started 2026-12-11)


> **Standing rule (user, 2026-12-12): get it perfect on stills BEFORE the full
> render.** "We did not need to render the entire video to see the problem … we
> just needed to see the different keys and the background … get it perfect
> before actually rendering the final cut. And that goes for future videos as
> well." Workflow: close-up stills of every instrument + 3-5 course frames +
> background check + measured audio → show the user → ONE full render (the
> final cut, ~80 min photoreal).

## NEW SONG: the exact recipe (the approved Snowman method, 2026-12-12)

Everything below the recipe is the history of how it was tuned (v1-v10);
this is the current method. Approved result: `snowman-inst3/snowman_final_plain.mp4`
(user: "really beautiful … I'm impressed"). The checks are ordered so that a
problem is caught at the cheapest step: **nothing gets a full render until the
user has heard the song and seen the stills.**

| # | Step | Cost | Catches |
|---|---|---|---|
| 1 | Notes + soundtrack WAV, **user ear-checks it** | seconds, no render | "doesn't sound like the song", wrong notes, tempo, instrument sounds, mix |
| 2 | Course + rough preview (labelled ROUGH) | ~5 min | ball path, spacing, overlaps, camera |
| 3 | Photoreal close-up stills | ~5 min | look of every instrument, background |
| 4 | Final render (resumable) + encode + checks | ~2-2.5 h | nothing new if 1-3 passed |

1. **Notes → MIDI → WAV (the whole soundtrack exists before any render).**
   - Melody from Hooktheory TheoryTab (human-transcribed, note by note; JSON
     URL in "Steps" below) → `<song>/hooktheory.json`. Not on Hooktheory →
     `official_hits.py`/`vocal_notes.py` (Demucs + pYIN: less exact, so the
     ear check matters even more).
   - Copy `snowman/instrument_arrangement.py` to `<song>/` and change only the
     song block: `SPEC` file, tempo (`DOTTED_Q_BPM` or the song's beat),
     `FIRST, LAST` beats (the famous ~30 s), `TONIC` (MIDI note of the key),
     instrument `ORDER` (Snowman v2: music box → glock → marimba → piano →
     steel drums → celesta, `PHRASE = 12` hits each), pad velocity 20. Run
     with `v2` → `arrangement.mid`, `melody.mid`, `instruments.json`.
   - Notes closer than ~0.13 s can't each get their own bounce: pick a section
     with a singable melody, or merge them.
   - Sounds: `~/rifeenv/bin/python mix_hits.py <song>/arrangement.mid <song>/melody_v2mix.wav 1=glock 2=marimba`
     (real VSCO glock/marimba, Steinway piano, soundfont rest; user's pick).
   - **Put the WAV in Downloads and let the user listen. Wait for the OK.**
     (Memory rule: I can't hear; the user confirms by ear.) Any fix here costs
     seconds.
   - **Generic arrangement (2026-12-12): `marble/song_arrangement.py <song_dir>
     [first last]`** replaces copying the Snowman script: reads
     `<song_dir>/<name>.raw.json` (TheoryTab, old or new format), spreads the
     six v2 instruments evenly (ceil(hits/6) each; a fixed 12 left Pompeii's
     crystal silent), merges only notes < 0.10 s apart (0.13 dropped 11 of
     Pompeii's 66 sixteenth pickups and broke the melody), pad velocity 20 on
     channel 5. Then `mix_hits.py … 1=glock 2=marimba`. First use: Pompeii
     chorus (TheoryTab `AQodBrEXgDl`, only the chorus has note data; 66 hits,
     23.5 s, 127 bpm) → Downloads "MARBLE - Pompeii audio preview.mp3" for
     the user's ear check. Its 0.118 s gaps need quick double bounces in the
     course (untested).
   - **User on that preview: "Pompeii is not the one, at least in the style it
     is right now. It doesn't sound that good."** Diagnosis: Pompeii's identity
     is the tom beat + "eh-eh-oh" chant; melody hits on ringing bells keep only
     its least distinctive part (Snowman works because its identity IS the
     melody). Test: `song_arrangement.py … --groove` (GM drums on ch 9: toms on
     every eighth, kick 1+3, clap 2+4, mid tom on 2&/4&; synth bass ch 7 in root
     eighths), `mix_hits.py` levels them like the pad (`BED_UNDER_DB` bass 12
     dB, drums 10 dB under the hits). Downloads "MARBLE - Pompeii with drums +
     bass.mp3". Lesson for picking marble songs: melody-led songs fit best.
   - **Last Christmas (user's pick, 2026-12-13, "a marble video that's super
     Christmas themed"):** TheoryTab `Wegl_EaamrY` (chorus, 34 notes, 108 bpm,
     15.8 s, shortest gap 0.28 s = no fast notes), `song_arrangement.py
     lastchristmas --repeat=2` (new option: section rounded up to whole bars,
     melody + chords repeated) → 68 hits, 33.6 s → `mix_hits.py`. Downloads
     "MARBLE - Last Christmas audio preview.mp3" for the ear check.
   - User: melody "sounds good", but "I don't really like the soft background
     music … doesn't fit". New `--bed=none|pad|xmas` (xmas = GM 4 electric-
     piano chords on ch 7 + GM jingle bell, key 83, in eighths on ch 9) and
     `mix_hits.py … under7=13 under9=16` (per-song bed levels). A/B sent:
     Downloads "MARBLE - Last Christmas A (no background).mp3" / "B (keys +
     sleigh bells).mp3".
   - User: "make the background like the underlying beat of the actual song and
     make it less noticeable". `--bed=beat`: soft 80s drum-machine groove (kick
     1+3, snare 2+4, closed hi-hat + sleigh bells in eighths) + synth bass on
     the chord root each beat; `mix_hits.py … under7=16 under9=17`. Downloads
     "MARBLE - Last Christmas C (soft song beat).mp3".
   - User on C: "a bit too overpowering, is that really the actual song's
     background?" Told the truth: Hooktheory has only melody + chords, so the
     beat is a generic 80s pattern in the song's style, not its programming.
     D: no hi-hat, snare velocity 60, bells softer, `under7=22 under9=24`
     (~7 dB down). Downloads "… D (much softer beat).mp3".
   - User on D: doesn't like the "shaking instrument" (sleigh bells) → E: kick
     + soft snare + bass only. Downloads "… E (soft beat, no bells).mp3".
   - User OK on E ("that's fine … as long as you're 100% sure that is the
     background": told plainly it is NOT the original backing, a generic beat
     in its style). Applied the Snowman notes: **halo softer + wider is now the
     default** (`photoreal.py` HALO_RADIUS 22, POWER 1.6, GAIN 0.5; plane 40),
     **Christmas glockenspiel** (`rebuild_course.sh <dir> xmas` → deep red /
     emerald / gold), **camera a bit further out** (user: "zoomed out a tiny
     bit": cam distance 6 → 6.7). Course `marble/lastchristmas-final/`
     (`make_course … FPS_60 12 6.7 28 0.5 0.1`: 68 keys, frames 73-2121, 34 s;
     overlaps 0/0). Stills at one hit per instrument checked + sent. Render
     queued behind the music box (waits for its end marker, then
     `render_frames.py` → Temp\lastchristmas_frames).
   - **Overnight queue independent of the Claude session (user: "even if this
     session goes cold"): `marble/overnight_queue.sh`**, started with
     `setsid -f bash marble/overnight_queue.sh > marble/overnight_queue.log
     2>&1 < /dev/null` (own session; survives VS Code/Claude closing, not a
     Windows reboot). Waits while any blender.exe runs, resumes a stopped
     render (deletes empty placeholder PNGs first, max 5 tries), then mixes +
     encodes and copies to Downloads ("MUSIC BOX - Sweden FINAL.mp4", "MARBLE -
     Last Christmas FINAL.mp4"); progress in `marble/overnight_status.txt`.
     **Fault found by testing first:** in this WSL shell `tasklist.exe` /
     `cmd.exe` are not on PATH and print nothing from a `\\wsl.localhost`
     cwd, so "no blender running" was reported mid-render (would have started
     a second render on top). Fix: full paths under /mnt/c/Windows/System32,
     run from /mnt/c.
   - **Overnight result (2026-12-13): it worked with no help.** Sweden finished
     03:23 → mixed + encoded + Downloads 03:24 → Last Christmas started 03:24
     (~2.7 s/frame, 92 min) → done 04:56 → encoded
     04:57 → "overnight queue finished". Last Christmas checks: 2049 frames,
     1440x2560 60 fps, 34.15 s; 68/68 notes have an onset within 40 ms (median
     +23 ms, the same +23 ms is in the source wav itself = detector/sample
     attack, so the encode added nothing); max luma step 1.37; contact sheet
     shows the Christmas glock palette + softer halo. **Fault: the course ends
     0.54 s after the last note, so the note was still ringing at -29 dB when
     the video stops (click risk).** Fix without re-render: re-mux with
     `-c:v copy -af afade=t=out:st=<dur-0.22>:d=0.2` (now -45 dB at the end).
     Do this for every course whose last note is under ~1 s from the end.
   - **User (2026-12-13): Pompeii on the back burner** ("hitting notes too
     quickly and there's too many notes"). Pick slower, melody-led songs.
2. **Course.** Copy the folder's `melody.mid` + `melody.wav` (= the approved
   mix) + `instruments.json` into `<song>-final/`, then
   `make_course.py <dir> FPS_60 12 6 28 0.5 0.1` (60 fps, gravity 12, camera 6,
   tilt 28°, solver envelope widened to the kit) → `marble/rebuild_course.sh <dir>`
   (kit v2 + hit FX + background + photoreal → `course_photo.blend`). Must
   print overlap checks **0 and 0**. Rough preview of the whole run:
   `render_course.py` on `course_final.blend` (EEVEE) at a low resolution
   percentage; tell the user it is ROUGH (a 32-spp test clip once looked like
   "static" to the user).
3. **Stills.** `closeup_stills.py -- <out> name:frame …` on `course_photo.blend`:
   one hit frame per instrument + 3-5 course frames, full 1440x2560 quality.
   Show the user; fix on stills (`rebuild_course.sh` takes ~1 min).
4. **Final.** `render_frames.py` (resumable PNGs; pause = kill that
   blender.exe by PID, resume = same command; ~4.2 s/frame) →
   `encode_frames.sh <frames> <song>/melody_v2mix.wav 60 out.mp4` (refuses if a
   frame is missing; the song strip starts on the first frame, no offset) →
   checks: note onsets vs hit times (librosa in `~/rifeenv`), per-frame luma
   jumps, contact sheet. Copy to Downloads, delete the PNGs after sign-off.
   Commands and numbers: "Final Snowman render: done" at the bottom.
- **Look defaults (user-approved):** warm palette (navy for colder songs), the
  faint warm glow behind the marble ("I really do like the faint background",
  2026-12-12), floating instruments, subtle hits, no bokeh dots, no snow.
  **Next song: make that glow a little less noticeable and more spread out**
  (user after the final, 2026-12-12: "a bit overpowering … maybe more spread
  out"): lower `HALO_RGB` / widen the halo plane's gradient in `photoreal.py`,
  check on stills.
- **Instruments:** current kit approved ("the notes that exist right now are
  good"); user wants more professional, fancier instruments over time.
- **Post defaults:** no burned-in text, clean cover frame, hook in the caption
  ("guess the song"). `hook_overlay.py` only if a song needs text.
- **Known weak spot to improve next:** glock bars "kind of bland".

Reels like @satisfy3dverse / @marvinblend: a marble bounces from key to key and
every hit plays one note of a melody. Research and why: `docs/growth-plan.md`
→ Idea 13. User asked for a first test on **"Me Rehúso" (Danny Ocean)**
(2026-12-11). Famous melodies are copyrighted compositions: fine for a test,
think twice before an account is built on them.

## Tools (all on this PC)

- **Blender 4.5** (Windows): `/mnt/c/Program Files/Blender Foundation/Blender 4.5/blender.exe`,
  driven from WSL; Windows paths via `wslpath -w` (UNC `\\wsl.localhost\Ubuntu\...` works).
- **Marble Studio (free edition) by Qik3D** v1.0.1, GPL-3.0. Got from
  Superhive (the user's free Superhive account, order $0, 2026-12-11; no card).
  Code read before installing: plain Python, no network calls (only a help
  link opens a browser), no scripts inside its .blend, CC0 HDRI from Poly
  Haven. Installed headless:
  `blender.exe --command extension install-file -r user_default -e C:\...\marble_studio_1.0.1.zip`
  (id `marble_studio_qik3d`). Free edition = bars as keys, plain wall, key
  colours by hand. Pro ($99) adds own models as keys (bells, ducks...), tracks,
  palettes, wall images, own marble: needed for the satisfy3dverse look.

## Steps (what worked)

1. **Melody → MIDI.** No free MIDI for most pop songs. Hooktheory TheoryTab
   has the melody note by note; its page loads public JSON from
   `https://www.hooktheory.com/v1/songs/public/<id>?fields=ID,xmlData,song,jsonData`
   (the id shows in the page's network requests). `jsonData.notes` =
   `{sd, beat, octave, duration, isRest}` in the song's key. Saved as
   `<song>/notes.json`, then `python3 marble/hooktheory_to_midi.py <song>/notes.json <song>/melody.mid`.
2. **Sound.** `python3 marble/synth_notes.py <song>/melody.mid <song>/melody.wav`
   (own bell/vibraphone synth: inharmonic partials + decay, small stereo room;
   no samples, no licences). Marble Studio imports `melody.wav` automatically
   because it has the MIDI's name and folder.
3. **Course.** `blender.exe -b --python marble/make_course.py -- <song dir (Windows path)> [FPS_30]`
   → empty scene, 1080x1920, `scene.mms.frame_rate = "FPS_30"` (must be set
   before Generate), `bpy.ops.mms.generate_course(filepath=melody.mid)`,
   saves `<song>/course.blend`. Me Rehúso: 73 keys, frames 37-567, course
   check clean, EEVEE raytracing on (glass marble), HDRI world.
4. **Render.** `blender.exe -b <song>/course.blend --python marble/render_course.py -- OUT.mp4`
   (FFmpeg H.264 + AAC from the sequencer audio). EEVEE ~0.6 s/frame at
   1080x1920 on the RTX 4070 Ti Super.

Look of the free edition (first stills): glass marble, coloured bars on posts
(orange / red / pink / slate), beige wall, camera following top-down-ish.
Clean but plainer than satisfy3dverse (their keys are themed objects).

## Test 1 result (2026-12-11): "Me Rehúso"

Rendered in 3.5 min: 1080x1920, 531 frames, 17.7 s, H.264 + AAC (the
`MMS_Song` strip sits at frame 37 = the first note). **Sync checked**: at
every note time the marble is on a key, between notes it is in the air.
Copy for the user: Downloads "MARBLE TEST - me rehuso.mp4" (delete after
review). Waiting for the user's verdict.

## Test 2 (2026-12-11): all instruments, HD, smooth

User on test 1: "not a bad start … a little bland … could be more HD and
smooth … can we add other instruments … the trumpet … all the different
instruments."
- **Arrangement**: `marble/build_arrangement.py <dir> <chorus notes.json>`
  builds `arrangement.mid` from Hooktheory's Intro (id yvmrLDazxOW: the hook
  + tresillo chord stabs) and Chorus (kwxAQzrLxKG): intro beats 1-16 then
  the chorus = 27.4 s. Tracks: trumpet lead (GM 56), electric-piano chord
  stabs in the 3-3-2 rhythm (GM 4), synth bass on the same rhythm (GM 38),
  dembow drums (kick every beat, snare/clap on the "a", soft hats).
  `melody.mid` (what the marble plays) = the lead **plus the intro chord
  stabs**, because the hook alone hits once per 2 beats (too sparse; the
  first v2 stills looked empty). 107 hits.
- **Sound**: FluidR3_GM soundfont (MIT; from Ubuntu's fluid-soundfont-gm
  package via `apt-get download` + `dpkg-deb -x` into `~/sf2`, no sudo) +
  fluidsynth from conda-forge (`~/fsenv`):
  `~/fsenv/bin/fluidsynth -ni -g 0.7 -r 48000 -F mix_raw.wav ~/sf2/x/usr/share/sounds/sf2/FluidR3_GM.sf2 arrangement.mid`,
  then `ffmpeg -af loudnorm=I=-14:TP=-1.5` → `melody.wav`.
- **HD + smooth**: `make_course.py <dir> FPS_60` now renders 1440x2560,
  60 fps, EEVEE 128 samples, motion blur, AgX "Punchy" look, exposure
  +0.45; wall bright lilac, keys in a saturated candy palette (set through
  each key's `MMS_KeyColor` + the wall material's Base Color). First pass
  with soft pastels was washed out by the HDRI (wall read beige-grey).
- Test 2 rendered (2026-12-12): 1440x2560, 60 fps, 1611 frames, 26.9 s,
  ~30 min (EEVEE ~1.2 s/frame); sync checked in the chorus. Downloads copy
  "MARBLE TEST 2 - me rehuso full band.mp4".
- Note for waiting on renders: `pgrep -f "<output name>"` also matches the
  waiting shell's own command line, so the loop never ends; wait on the
  Blender PID or the log's "Blender quit" line instead.

## Hit feedback (2026-12-12, for test 3)

`blender.exe -b course.blend --python marble/add_strike_fx.py -- course_fx.blend`:
each key gets keyframed custom prop `MMS_Glow` (0 → 1 at its strike frame →
0 over 0.3 s, strike frame = frame_start + (MMS_T − first MMS_T) × fps) read
by an OBJECT Attribute node into the key material's Emission Strength (×3,
emission colour = the key colour), a 10% squash-and-spring on the hit, and a
compositor Glare (Bloom, threshold 1) so only the lit key halos. Stills
checked: works; peak 6 washed the keys to white, now 3.

## Instrument kit + backgrounds (2026-12-12)

- **Kit** (`marble/build_instruments.py` → `marble/kit/instruments.blend`, sheet
  `kit/instruments_sheet.jpg`): trumpet, drum, xylophone bar, piano keys, hand
  bell, cymbal, glass bell, sleigh bells, all procedural (bmesh lathe profiles,
  bevelled curves, primitives), glossy materials (brass, chrome, gold, glass with
  raytraced refraction, candy coat). Built at the origin, strike face +Z,
  ~1.6 wide (a Marble Studio key's size). Showcase faults fixed on the way:
  glass rendered grey until `surface_render_method="DITHERED"` +
  `use_raytrace_refraction`; Standard view + 1200 W area lights blew out; the
  framing offset had sin/cos swapped. Waiting for the user's OK before use.
- **Backgrounds** (`marble/backgrounds.py`, `apply(scene, name)`; sheet
  `backgrounds/backgrounds_v2_sheet.jpg`): navy_bokeh, lilac_mirror,
  dusk_sparkle, winter_night (Snowman), mint_cream. Each = screen-space
  gradient (Window coords; a wall-space gradient is never seen because the
  camera follows the marble) + vignette + finish (low roughness + coat = keys
  reflect) + wall-space Voronoi accent (soft bokeh discs / sparkles / snow,
  lightly emissive, drifting past as the camera moves) + studio light
  (solid-colour world + soft sun) replacing the add-on's glasshouse HDRI,
  whose windows showed in glossy walls. User (2026-12-12): "decent … have a
  few backgrounds to choose between depending on the song … make them better".
- Hit glow peak lowered to 1.6 (3+ clips to white under the Standard view).
- Testing at 30 fps or short clips, finals at 60 fps (user, 2026-12-12).
- Video length target ~30 s (satisfy3dverse ~29 s).
- The add-on zip is kept at `~/marble_studio_1.0.1.zip` (not in the repo).

## "Marble on the same street" proof of concept (2026-12-12)

User liked the idea of setting marble music in the.same.street's uniform
dreamcore world and asked for a 10 s proof of concept built around viewer
psychology (curiosity gap, predictable hits + one impossible moment, visible
progress, payoff, loop).
- `marble/snowman/poc_audio.py`: Snowman chorus beats 6-43 (6/8, eighth =
  60/210 s), music box melody (GM 10), piano broken chords, string pad →
  `poc.wav` + `hits.json` (38 hits, last at 10.57 s).
- `marble/street_poc.py` (own engine, no Marble Studio): dead-straight winter
  street, houses both sides (ridge across the street so each roof is a peak),
  frosted round trees, goal house glowing at the vanishing point, glowing
  "snowball" marble dropping in from the sky (0.6 s pre-roll). Hops are exact
  ballistic arcs between hit points in the note gaps (v0 = (ΔP − ½gΔt²)/Δt,
  toy gravity 46); treetop contacts solved so the crown normal bisects the
  in/out velocity. Every hit lights that house's windows (progress bar); note
  19 drops into a chimney and the next note pops out of a chimney 3 houses on
  (with a puff); the landing lights every window. Blue-hour sky gradient
  (map the narrow horizon band 0-0.24), low warm sun from behind-left of the
  camera (from behind the houses it turned them muddy), Standard view,
  motion blur shutter 0.25, bloom.
- Faults fixed on the way: tiny dark glass marble was impossible to follow
  (now glowing white, r 0.2); white tree flash looked like a second marble
  (now warm gold, low); camera too far / too low (now follows the marble's x
  at 0.6, 4.8 behind, 3.7 up, lens 32).
- Render: 1080x1920, 30 fps, 384 frames, 3 min. Hook text "will it make it
  home?" overlaid with ffmpeg for the first 3 s. Downloads copy "MARBLE STREET
  proof of concept.mp4".

## Real vocals + lyrics version (2026-12-12): "Snowman", the famous middle

User: use the REAL song with real vocals, our hits on top, lyrics on screen,
start at the famous part ("this could be it … or we pivot").
- Audio: Instagram original-sound uploads through the Graph API `ig_audio`
  search (`softspots/meta.py search_audio(q, "original_sound")`, each result
  has a `download_url`). Whisper sorted them: several are sped up or slowed;
  "Snowman" (60 139 ms) is original speed with the whole chorus; the section
  starts at 25.0 s of it. Files in `marble/snowman/ig_audio/` (git-ignored).
  Major-label song: the first post is a mute/claim test before any queue.
- Notes: Demucs `--two-stems=vocals` (MIT, in `~/rifeenv`) → vocal stem →
  `marble/vocal_notes.py` (librosa pYIN + onsets → 91 notes).
- Words: Whisper large-v3 word timestamps on the stem; Whisper mishears Sia,
  so the wording comes from lrclib.net (free public lyrics API) via
  `marble/snowman/pick_lyrics.py` (prints only counts). **Claude must not
  type song lyrics: replies get "Output blocked by Content Filtering Policy"
  (2026-12-12).** All lyric/word files are `*.local.json`, git-ignored (the
  repo is public; a `git add marble` was rightly stopped once for this).
- `marble/snowman/vocal_hits.py` → `hits.json` (88 hits; the 3 longest gaps,
  ≥ 4 notes apart, are chimney teleports: the marble hides while she holds the
  note), `song.wav` (section + quiet bell per hit, git-ignored), `lyrics.ass`
  (karaoke `\kf`, Nunito Heavy from `marble/fonts/`, words snapped to the first
  sung note at/after their Whisper start; a line ends 0.27 s before the next
  appears or libass stacks them).
- `marble/street_song.py` (engine for a full song; held notes get lower
  gravity, apex ≤ 1.3) and `marble/finish_video.py` (burns in karaoke + hook).
- Render 1080x1920 30 fps, 974 frames, ~8 min. Downloads copy "MARBLE STREET -
  snowman real vocals.mp4". Waiting for the user's verdict.

**User verdict (2026-12-12): "completely horrible … it doesn't even sound like
Sia singing it, it doesn't even sound like Snowman … it looks all horrible …
not a go, we gotta rethink."** Lessons:
- Claude cannot listen to audio. Picking the clip by Whisper text + speed
  guesses chose an upload that is most likely a **cover / different singer**,
  not Sia. Next time: **the user ear-checks the audio candidates first**,
  before anything is built on them (send 3-4 short clips, labelled).
- The street look (white snow roofs, frosted trees, muted pastels, dusk) read
  as "horrible" at full length; the PoC's rough edges didn't get fixed by
  length. Don't scale a look up before the user likes the look itself.
- The project is paused pending a rethink; nothing here is queued or posted.

**Audio, second try (2026-12-12):** the user rejected the six original-sound
uploads ("these are just Snowman edits") and wants the real song's popular
part. The official library track page (instagram.com/reels/audio/1784395118303524,
"Sia · Snowman", 1.5M reels) gives a progressive AAC, but **only the first 30 s
of the song** (intro + the first sung line), not the famous middle. WSL can't
resolve the fbcdn host; download through Chrome by opening the src in its own
tab (instagram.com itself blocks repeated downloads). Next: the user supplies
the full track (e.g. a purchased copy) and we cut the popular part from it;
Claude does not rip YouTube (YouTube's terms).

## Plan A + twist (2026-12-12): proven format, the real song underneath

User: back to the proven Marble Studio format; the twist = the real song plays
(their videos rebuild the melody note by note with no vocals; the hits ARE the
melody). User ear-checked the official IG library clip (first 30 s of the
song) and is fine starting at the top.
- `marble/official_hits.py notes clip out_dir`: one MIDI note per sung note
  (Demucs vocal stem → vocal_notes.py), notes < 0.13 s apart merged → 67
  hits; `melody.wav` = the official clip + a soft bell per hit (git-ignored).
- `make_course.py <dir> FPS_30 10 7`: new optional args **gravity** (default
  24; a slow song spread the keys so far apart the frame was empty sky, 10
  keeps them close) and **camera distance** (default 10 → 7). Motion blur
  shutter 0.2 (0.5 smeared the background snow into streaks).
- `add_strike_fx.py` (hit glow) → `apply_background.py winter_night` →
  `render_course.py OUT 75` (new optional resolution percentage for quick
  1080p tests).

**User (2026-12-12) on the real-song test: "this just doesn't work at all, let's
go back to the no lyrics proven thing … the visuals need to be more clear, it
almost looks foggy" + "I might want the different instrument things".**

## Instruments version (2026-12-12): Snowman, no vocals, every hit an instrument

- `marble/snowman/instrument_arrangement.py` → `marble/snowman-inst/`:
  Hooktheory chorus beats 6-107 at dotted-quarter 66 (30.6 s), 90 hits; the
  instrument changes every 12 hits (xylophone → glass bell (celesta) → hand
  bell (tubular bells) → piano keys → trumpet → …) and each hit is rendered
  with THAT instrument's GM sound, over a soft string pad (FluidR3_GM).
  `instruments.json` = instrument per hit.
- `marble/add_instruments.py course.blend instruments.json out.blend`: each
  key gets its kit instrument as a child (shared mesh), long side ACROSS the
  frame (key local X; along the key's Y they pointed at the camera end-on),
  long ones 1.3 wide, round ones 0.95, top on the key's strike face; plank +
  Key Base hidden; the key still drives timing, squash and glow.
- `add_strike_fx.py` now glows the instruments too, glass gets a soft lilac
  glow (white flash before), and **no compositor bloom** (it hazed the frame).
- **Fog fix** (stills A/B): the glossy wall reflected blurry ghost keys + bloom
  haze. winter_night is now a satin wall (rough 0.35, no coat), sky light 0.25,
  sun 3.0.
- `make_course.py <dir> FPS_30 12 7 20`: 5th arg = camera tilt in degrees
  (looking down 20° shows instrument tops; the default -5° saw them edge-on).

## Kit v2 + Snowman v2 (2026-12-12 evening)

**User on "MARBLE - snowman instruments": "not horrible, but not the best … the
instruments are kind of low quality, it does not look like that much effort is
put into them … some of them overlap with each other and are placed kind of
weirdly … the background noise is a little bit overpowering … needs to be a
little quieter."**

What was wrong (from the frames):
- **Overlap:** Marble Studio's solver keeps keys clear for its own 0.4 x 0.08
  plank (capsule `HALF_W 0.2`, `CAP_R 0.04` in `course_tests.py` / `key_shape.py`
  / `ring.py` / `solver.StyleParams`). v1 stretched instruments to 1.3 wide on
  keys spaced for 0.4.
- **Odd placement:** bells, trumpets and glass domes look wrong once a key tilts
  (keys turn to any angle) and are odd landing spots.
- **Low effort look:** primitives with flat plastic materials.

Fix, all repeatable:
1. `build_instruments_v2.py -- marble/kit` → `kit/instruments_v2.blend` +
   `kit/instruments_v2_sheet.jpg`. Six bar-shaped pieces, each inside ONE slab
   (1.0 wide, 0.2 thick below the strike face, front-to-back capped at ±0.25):
   rainbow glockenspiel (anodized, colour per note), rosewood marimba (arched
   underside, red cord), piano (ivory + lacquer, black keys behind the contact
   line), steel pan (hammered chrome, note domes, red skirt), walnut music box
   (brass corners, inlay, keyhole), ice crystal bar (tinted glass, glowing core).
   Procedural wood grain, bevels everywhere. The builder prints an envelope check.
   - Fully metallic anodized and clear glass went navy / invisible against the
     night wall: anodized is metallic 0.45 + full coat; glass is tinted, 75%
     transmission.
   - Depth is capped because the camera looks down 28°: 0.9-deep steel pans
     stacked in a drop overlapped ON SCREEN although clear in the course plane.
2. `backgrounds.py` adds three **camera-parented softbox area lights** with low
   diffuse / full specular (`reflection_lights`): metal only looks like metal
   when it reflects something bright. (EEVEE can't reflect emissive cards behind
   the camera, but area-light highlights do show.)
3. `make_course.py <dir> FPS_30 12 7 28 0.5 0.1`: args 6-7 widen the solver's
   key envelope to the kit's slab (patches the add-on's module constants and
   default args in memory before Generate; nothing in the add-on is edited).
4. `add_instruments.py course.blend instruments.json out.blend v2`: places v2
   pieces 1:1, sets the glockenspiel colour by pitch class, then prints two
   checks: overlapping pairs in the course plane and on screen (projected along
   the camera tilt). **Same kit on the old unpatched course: 6 overlapping
   pairs; on the patched course: 0 and 0.**
5. `snowman/instrument_arrangement.py v2` → `snowman-inst2/`: music box (GM 10) →
   glockenspiel (9) → marimba (12) → piano (0) → steel drums (114) → celesta (8),
   12 hits each; **pad velocity 46 → 20**: pad measures −41.6 LUFS against the
   melody's −21.1 (20.5 dB under; checked by rendering each part alone).
6. Then as before: `add_strike_fx.py`, `apply_background.py winter_night`,
   `render_course.py` (~34 min for 936 frames at 1440x2560, 128 samples).
   **Give render_course.py a Windows path** (e.g.
   `C:\Users\<you>\AppData\Local\Temp\x.mp4`), then move the file: an output
   path under `\\wsl.localhost\...` rendered every frame and wrote NO file, with
   no error (lost 34 min, 2026-12-12).
7. **Better sounds** (`marble/mix_hits.py`, run with `~/rifeenv/bin/python`,
   needs `mido`): `mix_hits.py snowman-inst2/arrangement.mid snowman-inst2/melody_v2mix.wav 1=glock 2=marimba`.
   - Glockenspiel + marimba = **real recordings, VSCO 2 CE (CC0)**, in
     `~/samples/vsco2ce/` (download list in the script's docstring). Every VSCO
     file sounds **one octave above its name** (pYIN: "C4" marimba = 526 Hz).
   - The rest from **MuseScore_General.sf2** (MIT, `~/sf2/msg/`, from
     ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/): only its piano
     is new (sampled Steinway); celesta, music box, glockenspiel, marimba and
     steel drums there are still FluidR3 samples, so a soundfont swap alone
     changes little.
   - Each instrument is levelled by the median RMS of the first 150 ms after its
     hits (whole-stem RMS left the marimba 5 dB quiet): all six land within
     1.6 dB. Pad 20 dB under. Hits within 15 ms of the note times (onset check).
   - The rendered video keeps its timing: mux the new wav over it with ffmpeg
     (audio t=0 = first note = first video frame).
8. **Result (2026-12-12):** `snowman-inst2/snowman_v2.mp4` (git-ignored), 1440x2560
   30 fps, 31.2 s; new audio vs Blender's own track 3 ms apart (onset
   cross-correlation). Downloads copies for the user: "MARBLE - snowman v2.mp4",
   "MARBLE instruments v2.jpg" (delete once reviewed). Still weaker, told the
   user: instruments small in frame (camera 7 could go ~6), steel pan a bit
   glassy, piano keys glow/squash but don't press down, CG-toy look (not 73box
   photoreal).

## Snowman v3: photoreal (2026-12-12 evening)

**User on v2: "not bad … it almost looks like it is 30 FPS … the background
just kind of looks a little bit bland and low definition … the notes could look
more HD or like 4K … these videos literally look too real to be true … re-render
with all that in mind and any other improvements you can think of."**

Pipeline (folder `snowman-inst3/`, same notes and audio as v2):
1. `make_course.py snowman-inst3 FPS_60 12 6 28 0.5 0.1` (60 fps, camera 6
   instead of 7 = bigger instruments) → `add_instruments.py … v2` (0 / 0
   overlaps) → `add_strike_fx.py` → `apply_background.py winter_night`.
2. **`photoreal.py course_final.blend -- course_photo.blend [samples 96] [fstop 1.0]`**:
   - Cycles on the RTX 4070 Ti Super (OptiX), adaptive 0.01, OptiX denoiser,
     no caustics, persistent data. **~2.7 s/frame at 1440x2560** (60 fps, 31 s
     = 1873 frames ≈ 85 min).
   - World: Poly Haven `studio_small_09_2k.exr` (CC0, `~/hdri/ph/`) lights and
     reflects; the camera sees a screen-space night gradient with a vignette.
   - Flat wall hidden; ~540 fairy lights 8-32 units behind, three dim
     brightness tiers, out of focus = soft bokeh.
   - DOF on the marble at f/1.0 (non-physical on purpose: real f/2.8 gave
     ~4 px blur at this distance), shutter 0.15, softboxes reflection-only,
     roughness micro-variation on the kit, clean glass marble.
3. `render_course.py` enables the GPU itself (`cycles_gpu.py`).
4. **Result:** `snowman-inst3/snowman_v3.mp4` (git-ignored), 1440x2560 60 fps 31.2 s,
   rendered in ~60 min; v2mix audio muxed on, 0 ms off Blender's track. Downloads
   copy "MARBLE - snowman v3 photoreal.mp4" (v2 copy deleted).

Faults hit (all fixed):
- **Rendered on the CPU without saying so** (38 s/frame): the Cycles device is
  a user preference, not saved in the .blend. Every render script calls
  `cycles_gpu.enable()`.
- A lit backdrop plane read as a flat wall with a hard edge → dropped.
- Fairy lights at emission 18 clipped to solid cream balls → 1.6 / 3.2 / 6.0.
- f/0.5 softened keys right beside the marble, shutter 0.35 smeared every key
  (the camera tracks the ball), 48 samples left blotches in the glass.
- Marble Studio's marble swirl + air bubbles turned into grimy white flecks →
  replaced with clear glass.

## Snowman v4 = v3 + polish (2026-12-12 evening)

User: "if we can make it better then make it better" + "this isn't hurting my
GPU or CPU right?" → **GPU check:** stills at 94% load peaked at **57 °C,
178 W** (RTX 4070 Ti Super; fine). A full render logs `nvidia-smi` every 60 s.
- **Piano key presses down:** the marble always lands at the instrument's
  centre, so the kit's middle white key is its own mesh (`Inst2_PianoKeyMid`);
  `add_instruments.py` parents it to each piano, `add_strike_fx.py` dips it
  3.5 cm on the hit (back up in 0.2 s) and glows it with the piano.
- **Snowfall** (`photoreal.py`): three layers (in front 139 flakes, behind 527 +
  503), 0.85 / 0.6 / 0.4 units/s with a slow noise sway; light emission so they
  read against the night.
- **128 samples** (cleaner glass), and `render_course.py OUT hq` writes a
  near-lossless master (PERC_LOSSLESS) → x264 crf 16 for upload (Blender's
  HIGH was ~9.6 Mbps, thin for dark gradients).
- **Result:** `snowman-inst3/snowman_v4.mp4` (git-ignored), 1440x2560 60 fps,
  rendered in ~80 min (~2.5 s/frame), GPU peak **63.8 °C**; Blender's
  PERC_LOSSLESS master came out at only ~15 Mbps, final x264 crf 16 slow = 12.8 Mbps;
  audio 0 ms off. Downloads copy "MARBLE - snowman v4.mp4" (v3 copy deleted).
  Chat uploads cap at 30 MB: send a crf 23 preview.
- **Next quality steps (told the user, not done):** real scanned CC0 textures
  (Poly Haven wood/brass/chrome) = biggest jump; rim lights + grade + light
  sharpening; render at 4K and downscale to 1440x2560 (~2.25x time). A faster
  GPU only makes it faster, not better.

## v5 look, checked on stills only (2026-12-12 night)

User on v4: "it does look a little bit low quality … the background like snow …
just looks fuzzy" and "the actual instruments are kind of low quality and low
effort, especially the piano keys". Fixed and checked on stills (no full render,
per the standing rule):
- **Background "B"** (A/B/C stills on one frame): ~50 big soft lights 22-40
  units back, snow off (`SNOW = False`). Hundreds of small soft dots read as
  grain and compress badly on Instagram.
- **Real scanned wood** (Poly Haven CC0 2k: `rosewood_veneer1` marimba,
  `dark_wood` music box, `oak_veneer_01` rails; in `~/textures/ph/`, packed into
  `kit/instruments_v2.blend`), box-projected (no UVs), lacquer coat.
- **Piano rebuilt:** 9 slim keys (pitch 0.105, 6 mm gaps), 6 tapered ebony keys
  C# D# F# G# A# C# kept behind y = 0.105 (marble clearance), key slip, rounded
  cheeks, fallboard + felt + brass line; key 4 (x = 0) = the pressed key.
- **Glockenspiel:** metallic 0.9 + brushed streaks + coat (0.45 looked like
  pastel plastic under Cycles).
- **Hit glow:** chrome/brass get a soft warm glow ×0.2, glass ×0.12 (a white
  emission flattened the steel pan into a white blob).
- **Marble:** Marble Studio's marble materials have separate Cycles and EEVEE
  outputs; wire every output (only EEVEE got the new glass at first). Candy-red
  ribbon with a faint glow (rendered grey without it).
- **Rim light:** 8x3 area light behind the course, aimed back at the camera.
- Tools: `marble/rebuild_course.sh <dir>` (kit → fx → background → photoreal,
  ~1 min) and `marble/closeup_stills.py -- <out> name:frame …` (~3.5 s/still).

### v6 stills (2026-12-12 night): "make the notes literally perfect … background more shiny?"
- Glockenspiel: **stamped note letter** per bar (text object child, `K2 Engrave`,
  from MMS_Pitch, at x = -0.17); anisotropy removed (no UV tangents → a radial
  swirl on the bars; streaks come from the bump); felt deep red (0.30, 0.012,
  0.02; the brighter red read as pink plastic); steel-pan skirt deep lacquer red;
  ivory warmer and glossier.
- "Shiny" background tests on one frame: a **glossy lacquer wall** behind the
  course reflects the bright studio HDRI → grey wall + visible instrument
  shadows: rejected. A **soft blue glow behind the marble** (camera-parented
  transparent emission plane with a spherical gradient, 45 units back) = S2,
  offered to the user next to B.

### v7 stills (2026-12-12 night): "the dots in the background don't look the best … the notes look a little bit cheaply made"
- Background: bokeh dots off (`BOKEH = False`); the soft blue halo behind the
  marble ("S2") is now built by `photoreal.py`.
- Stands removed (they made each bar read as a toy bench): glockenspiel = a
  floating polished bar with a crisp one-segment chamfer + chrome rivets;
  marimba = floating rosewood bar with brass grommets; crystal = floating
  faceted bar. Glockenspiel colours = deep jewel tones by pitch class (`JEWELS`
  in add_instruments.py; the pastel rainbow read as a toy).
- Known: a metal bar whose top faces straight up reflects the bright overhead
  part of the studio HDRI and looks lighter (the F bar).

### v8 stills (2026-12-12 night): "is this really the best we could do?"
- **Real room light:** `photoreal.py` now lights + reflects with Poly Haven
  `christmas_photo_studio_01_4k.exr` (CC0; warm room, tree, fireplace;
  `~/hdri/ph/`), rotation 180°, softboxes + sun at half. Biggest realism jump
  since Cycles: metal, glass and wood now reflect a real room.
- Tried the room as the visible background too (pre-blurred with a disc kernel
  so its lights become bokeh, `bokeh_blur.py` idea, tilted so the tree sits behind
  the course): muddy dark brown, its few small lights make no real bokeh →
  rejected. The camera sees the gradient + halo; palettes `warm` (default, dark
  amber + golden halo, matches the room) and `navy`. Args: `photoreal.py -- out
  [samples] [fstop] [xmas|studio] [warm|navy]`.
- Cost: stills went from ~3.5 s to ~11-12 s at 128 samples (the room's many
  bright lights keep adaptive sampling busy) → a full render would be ~5-6 h.
  To try before the final: 2k HDRI for lighting, threshold 0.02 / 96 samples.
- User (2026-12-12): "both of these are not bad … maybe we could use both of
  them depending on the type of song" → keep both palettes; pick per song (warm
  = cosy / Christmas / slow; navy = cool / modern / night).

### Pro-modelled instruments (user: "the professional model instruments … could be extremely clean. Let's try", 2026-12-12)
- **BlenderKit** (`/api/v1/search/`, public): free instrument models are thin
  (most good ones are on the paid plan): "Kids Musical Instrument Set",
  "KeyBoard Rainbow", "Steel-drum". Downloads go through the add-on.
- **Sketchfab** (`api.sketchfab.com/v3/search?downloadable=true`, public search;
  downloads need the user's free-account API token from
  https://sketchfab.com/settings/password, kept in `~/.sketchfab_token`, never
  in git or chat). Candidates, all **CC BY** (credit the creator in the caption):
  glockenspiel "Metalófono Cromático 25 Notas" (ruzzek, f864735d…, 340k faces),
  marimba (3DVault, f0829ad1…, 559k), piano close-up keys (shakiller,
  aafcb756…). Skipped: NonCommercial licences, branded models (Casio,
  Schoenhut), game fan-art. Nothing good for music box / steel pan.
- Plan: extract ONE bar / a key section from each model, fit it to the
  1.0 x 0.2 slab, keep its materials; check on stills before any render.
- 2026-12-12: tried "Continue with Google" on sketchfab.com (login + signup
  pages, owner Chrome profile) in the user's Chrome → back to
  `/login?error_code=1` both times; console full of `ERR_BLOCKED_BY_CLIENT`
  (an ad blocker blocking Sketchfab scripts is the likely cause). Next: allow
  sketchfab.com in the blocker, or the user signs up once by hand.
- **Result (2026-12-12):** the user signed up to Sketchfab; token saved to
  `~/.sketchfab_token` (chmod 600, `Authorization: Token <t>`; `/v3/me` = 200).
  Downloaded the three CC BY candidates (glb) and rendered them in the same
  Christmas-room light: the glockenspiel bars are 2 mm metal plates in a
  case, the marimba is a low-res game-style asset, the piano keys are plain
  ~500-poly boxes. **None beat our kit** (comparison sheet sent to the user), so
  not used; downloads deleted. Better models would mean paid assets
  (BlenderKit Full plan) or a commissioned modeller, not free libraries.

### v9 stills + motion test (2026-12-12 night): "and we can't make them better?"
- **Wear:** `photoreal.py` `_wear()` on every glossy K2 material: smudge patches
  (noise 3.5, +0.09 roughness) + sparse micro-scratches (Voronoi distance-to-edge,
  +0.14, masked); wood keeps its scanned roughness; felt/velvet untouched.
- **Music box:** glass lid (strike face) over the mechanism: pinned brass cylinder
  (140 pins), 24-tooth steel comb, spring barrel, gear, red velvet; hidden warm
  LED strips (35) under the rim light the inside; clear glass + LEDs excluded
  from the hit glow (a glow turned the lid lilac-white). At steep course angles
  the lid mostly reflects the room, so the inside shows only on flatter boxes.
- **Steel pan:** grooved borders around each note (thin metal tori).
- **Hit wobble:** `add_strike_fx.py` rocks the struck instrument about its depth
  axis, 2.5° peak, 7 Hz, τ 0.18 s, 0.6 s (keyframed per frame).
- Motion check without a full render: `clip.py`-style render of frames 330-450 at
  50 % / 32 samples = 2 min (Downloads "MARBLE v9 wobble test (low-res).mp4").
- User on v9 clip: "the effect when the ball actually hits the thing is a little
  bit too much" → glow 1.6 → 0.65 with a longer 0.45 s fade, squash 10 → 5 %,
  wobble 2.5° → 1.2° (τ 0.14 s). Before/after clip of frames 330-450 sent.
- User: the keys "look like they have static". Causes (all ours): the brushed-
  streak bump on the glockenspiel (noise scaled 300 along the bar) sparkled frame
  to frame, the v9 micro-scratch lines flickered, the hammered bump on the pan
  (0.25) shimmered; plus test clips at 32 samples add grain. Fix: no brushed
  bump (smooth polished bars), scratches off (smudges stay: large scale, no
  flicker), hammered bump 0.12. **Lesson: no fine high-frequency detail in
  roughness/bump on moving objects; judge grain only at final samples (128).**
- **"Static" root cause found:** after removing the fine textures the sandy
  speckle stayed → render noise. Tests on one glockenspiel crop (high-pass std):
  OptiX 128 spp 4.57; softer lighting HDRI 4.43; halo/LEDs off ~4.6 (not them);
  OptiX 512 spp 3.10 (14.5 s/frame); **OpenImageDenoise ACCURATE/HIGH on GPU at
  128 spp 2.94 (4.4 s)** → now the default in `photoreal.py`.
- In motion (full-quality 1 s clip, frames 350-410, crop on the glockenspiel):
  fine frame-to-frame flicker 1.53 → 1.39, grain 4.01 → 3.73 (OptiX → OIDN).
  Full-res frames now take ~6.5-7.5 s → a full 1873-frame render ≈ 3.5 h.
- User couldn't see a difference between OptiX and OIDN final-quality clips
  (true: ~7-9 %). The static they saw was mostly the **quick test clip** (50 %
  res, 32 spp, plus the since-removed brushed bump/scratches): side-by-side of
  the same moment, quick test vs final quality, sent. **When showing motion
  tests, say they are low quality, or show a full-quality crop.**
- **Music box mechanism now visible:** the old "lid seam" was a full dark slab
  covering the whole opening (brighter LEDs changed nothing, which gave it
  away); now a thin outline outside. Lid glass IOR 1.12 ("museum glass", weak
  reflections). The brass cylinder, pins, comb and velvet show through the lid.
  Music-box frames render slower (~20 s); full render estimate ~4-5 h.

### v10 sound (2026-12-12): real recordings for the last three instruments
- User: "if it will make it look better we should do it, right?" → do the small
  leftovers too. The "pale bar" turned out to be the hit glow (same bar deep
  emerald one frame before the hit), already toned down.
- New samples (download once, outside the repo; `sample_roots.py` writes each
  folder's measured `roots.json`):
  - **steel drum**: jlearman.SteelDrum (Unlicense / public domain, hand-made
    Trinidad drum), velocity layer 4, `~/samples/steeldrum/` (names correct).
  - **music box → Tanzanian kalimba** (plucked metal tines like a music-box
    comb), VCSL (CC0), `~/samples/vcsl/kalimba/`: traditional tuning between
    Western notes → measured roots, only samples whose name and measurement agree.
  - **crystal → hand chimes**, VCSL (CC0), `~/samples/vcsl/handchimes/`: files
    sound one octave above their names.
  - `_fine_tune()` shifts every named root by its measured cents.
- Tuning check (each note rendered alone, pYIN): median 3 c for music box,
  marimba, steel pan, crystal; glock 13 c (worst 23). Measuring inside the full
  mix gave nonsense (ringing notes overlap) — always check notes in isolation.
- `mix_hits.py arrangement.mid out.wav 0=musicbox 1=glock 2=marimba 4=steelpan 6=crystal`
  → `snowman-inst3/melody_v10.wav`. Piano stays MuseScore's sampled Steinway.
- A/B for the user's ears (memory rule: I can't hear): Downloads "MARBLE sound A
  vs B.mp3" = music box A/B, steel pan A/B, crystal A/B.
- **User's ear test (2026-12-12): music box A, steel pan A, crystal "can't tell"
  → A.** Final audio = `snowman-inst2/melody_v2mix.wav` (real glock + marimba,
  MuseScore Steinway, soundfont music box / steel drums / celesta). The v10
  samplers stay in `mix_hits.py` for later songs.

### Resumable final render (2026-12-12)
User wants to game while it renders → `render_frames.py` (PNG per frame,
`use_overwrite=False` + placeholders: re-running the same command resumes) into
`C:\Users\<you>\AppData\Local\Temp\snowman_frames\`, then
`encode_frames.sh <frames> melody_v2mix.wav 60 snowman_final.mp4` (refuses if a
frame is missing/empty). **Pause** = kill that blender.exe by PID (check
`tasklist /FI "IMAGENAME eq blender.exe"` so the user's own Blender is never
touched); **resume** = same command. Measured ~5 s/frame → ~2.5-3 h for 1873
frames. Gaming at the same time works but both slow down (render uses ~95 % GPU,
little VRAM).

### Final Snowman render: done (2026-12-12)
- 1873 frames, 19:55 → 22:06 (2 h 11 min, ~4.2 s/frame on the 4070 Ti Super,
  OptiX device + OIDN denoise). GPU peak 65 °C. User gamed during it.
- Audio alignment: the scene's sound strip `MMS_Song` starts at frame 73 = the
  first PNG, so `encode_frames.sh` needs no offset (check with a strips dump if
  a course's range ever changes). Encode took 50 s → 1440x2560, 60 fps, 31.2 s,
  44 MB.
- Checks: 90/90 note onsets (librosa, `~/rifeenv`) match a hit, median +9 ms /
  max 26 ms (detector latency; under 2 frames). Per-frame luma scan: largest
  frame-to-frame jump 0.84/255 (no flicker, no black/missing frames). Contact
  sheet + full-res crops clean.
- **Hook + cover without re-rendering: `hook_overlay.py IN OUT "line 1|line 2"
  [cover_frame] [seconds]`.** Nunito Heavy at 5.8 % of width, warm white, thin
  dark edge + soft shadow (without the edge, an instrument passing behind made
  the end of a line hard to read), top at 17 % (clears the Reels header and the
  4:5 grid crop), 3.0 s then 0.5 s fade, audio copied. Fault: `-shortest` with a
  looped PNG cut 3 frames; use `overlay=…:shortest=1` instead.
  Snowman: "Snowman, but every note|is a different instrument", cover = frame
  780 (marble on the piano), 🎄 goes in the caption (drawtext/PIL can't colour
  emoji).
- Masters (git-ignored mp4): `snowman-inst3/snowman_final_plain.mp4`,
  `snowman_final_hook.mp4`; cover `snowman-inst3/snowman_cover.jpg` (frame
  780, no text). PNG frames deleted after sign-off.
- **User verdict (2026-12-12): "really beautiful … I'm impressed … maybe this
  is just perfect for now."** Music boxes "extremely beautiful"; glock bars
  "pretty good, kind of bland" (the one thing to lift on the next song: richer
  bar finish/colour); marimba and pianos "pretty damn good".
- **User picked the PLAIN version (no hook text): "keep it more clean".**
  Caption idea from the user: "guess the song" (so the cover/caption must not
  name the song). Default for marble Reels from now on: no burned-in text,
  clean cover frame, the hook goes in the caption. `hook_overlay.py` stays
  for when a song needs it.
- Not posted yet: which account it goes on is still open.
