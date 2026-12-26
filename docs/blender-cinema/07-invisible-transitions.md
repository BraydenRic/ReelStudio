# 07 — Invisible Transitions ("Everything Becomes Something Else")

**Created:** 2026-12-26
**Status:** IDEA, parked. Nothing has been built, rendered or tested. It waits until Shot 01 ships (`05`, "Zero Scope Creep").
**Owner:** *"I think this idea would be sick for like insanely clean unnoticeable transitions"* (2026-12-26). The reference was a video he had seen of rice turning into a flock of birds.
**Related:** `docs/growth-plan.md` idea 7 (@elite.scaleco's smooth transitions) and `docs/style-library.md`, "Perfect-loop Reels" (ring of frames).

**The idea in one line:** one continuous shot where thousands of small things turn into thousands of different things, and the viewer can't point to the moment it happened.

---

## 1. Why it works

From far enough away, sand, rice, birds, snow and stars are all moving specks. Measured for our format (1440×2560, 34 mm lens, 36 mm sensor):

| Object | Distance | Size on screen |
|---|---|---|
| Sand grain, 0.5 mm | 1 m | 1.2 px |
| Sand grain, 0.5 mm | 0.3 m | 4.0 px |
| Starling, 0.4 m wingspan | 500 m | 1.9 px |
| Starling, 0.4 m wingspan | 300 m | 3.2 px |
| Starling, 0.4 m wingspan | 50 m | 19 px (wings are readable) |

So a grain close to the lens and a bird far away are the same dot. **Swap the object while it is about 3 px or smaller, then bring it closer.** (3 px is a starting guess, to be checked in the first grey-box.)

## 2. Rules for a switch nobody notices

1. **Every speck keeps its identity.** Grain #412 becomes bird #412 in the same place, at the same speed and heading. No fading one crowd out and another in.
2. **Never all at once.** Give each speck its own switch time, spread over 1–1.5 s.
3. **Motion never pauses.** Speed and direction carry through; the wind's path bends gradually into the flock's path.
4. **Match size, brightness and blur** on both sides. Same light, same 180° shutter.
5. **Keep the camera moving the same way** through the switch.
6. **Give the eye something else to follow**, such as a gust front or the flock's leading edge.
7. **Then prove it.** After the switch, let the new thing get big enough to be unmistakable, or there is no payoff.

## 3. First concept: Sand → Birds → Stars

12 s, 9:16, 24 fps, 288 frames, one shot, no cuts.

| Time | Frames | What happens |
|---|---|---|
| 0–2 s | 1–48 | Wind tears sand off a dune crest. Already moving on frame 1. |
| 2–4 s | 49–96 | A gust lifts the sand. The camera tilts up with it until only specks and sky are left. |
| 4–5.5 s | 97–132 | **Switch 1.** Grains become birds, one by one, all ~3 px or smaller. |
| 5.5–8 s | 133–192 | The flock turns and sweeps toward camera. Wings are readable: the payoff. |
| 8–10 s | 193–240 | The flock climbs away and shrinks while dusk falls to night. |
| 10–11 s | 241–264 | **Switch 2.** Each bird slows, stops flapping and settles as a star. |
| 11–12 s | 265–288 | The stars hold. |

- **This needs its own shot.** Shot 01 is a city view, so it has no dune crest or empty sky to do this in. Its sun, haze and blowing-sand setup (`atmos.py`) is worth reusing.
- **Loop, later:** the stars drift down and land as sand on the crest. The opening would then have to be moonlit too, so prove the two switches first.

## 4. How to build it

**Use Blender for the switch, and AI only if it beats the Blender version.** Blender is the only option here that guarantees rule 1.

### A. Blender (main route)

1. **Simulate outside Blender** in numpy, as `88chimes/lab` does: one array of positions per frame, same index all the way through. Three stages: wind, flock, star positions, with each speck blending between them on its own schedule.
2. **Flocking is cheap.** A rough neighbour search plus steering test took 26 ms a frame for 20,000 birds on this PC's CPU, so it costs 0 CCU. Start with 5,000–10,000.
3. **Load it as one point cloud** and use Instance on Points with a per-point `stage` attribute to pick grain, bird or star. Offset each bird's wing flap by its index.
4. **Check in Blender:** 5.2.6 LTS has the needed nodes (Simulation Zone, Instance on Points, Index Switch, Named Attribute) and built-in Boids particle physics (checked 2026-12-26). The numpy route is preferred because it makes keeping identity simple.

### B. AI start and end frames (cheap test, or a bridge)

Give the model the last frame of one thing and the first frame of the next, and it invents the middle.

- **Make the end frame by editing the start frame,** so each bird sits where a grain was. Two unrelated images tend to give a mushy blend.
- **Google Flow:** Video → Frames → Start and End. A 4 s Omni test at 360p is 4 credits. Check the account isn't in its "unusual activity" cooldown first (`HANDOFF.md`).
- **Open models on Colab:** Wan 2.2 14B and LTX-2.5 both have first/last-frame workflows in ComfyUI. LTX-2.5's weights need a licence request on Hugging Face first. Not run here yet.
- **Keep AI off buildings.** Our own research (`README.md`) found full-frame AI video crawls on windows and straight lines. Sky and specks only.

### C. Hidden cut (fallback)

Two separate shots joined while everything is fast, tiny or blurred. Position, direction and light must match on both sides.

## 5. Approval steps

Same gates as `05`, with one extra check at the start:

1. **Dots only (local, 0 CCU).** Plain white dots on a flat sky, no dune and no bird model. If the *movement* doesn't already read as sand, then birds, then stars, no render will save it.
2. **Grey-box** with simple birds and the real camera. Owner approves as video, not stills.
3. Lookdev, playblast and final render through the normal gates.

**Pass or fail for the switch:**
- Show it to someone who doesn't know the trick and ask when it changed. If they can point to the moment, it fails.
- Compare each frame with the next. The switch should not spike above the frames around it.
- `scripts/qa_full.py` looks for morphs, so it may flag the switch on purpose. Only accept flags **inside** the planned switch frames; anywhere else is still a fault.

## 6. The breakdown video

**"Follow this one grain."** Replay the shot with a single speck marked in red, from sand to bird to star. It proves the trick is real, uses the same render, and gives people a reason to watch again. It fits the causal reveals in `04` better than another wireframe wipe.

## 7. More pairs for a series

| From → to | What they share |
|---|---|
| City windows at night → fireflies → stars | Warm points of light |
| Snow → cherry blossom | Slow, drifting fall |
| Campfire embers → lanterns → stars | Rising glow |
| Fingerprint → dune ridges from above | Curved parallel lines |
| Iris of an eye → storm from orbit | Ring around a dark centre |
| Rain on glass → city lights from a plane | Scattered bright dots |

Each video can end on what the next one starts with, so the series forms one long chain. Rice → birds has already been done, so use it as a reference and don't copy it.

## 8. Still to decide

- [ ] Which account it goes on (`05` suggests a new flagship account for the cinema work).
- [ ] Sound: wind that becomes wingbeats, then near-silence for the stars?
- [ ] Is 12 s right, or should the first test be just sand → birds in 6–8 s?

## Sources (search summaries, 2026-12-26)

- Wan 2.2 first/last frame in ComfyUI: https://blog.comfy.org/p/wan22-flf2v-comfyui-native-support
- LTX-2.5 in ComfyUI, including the licence step: https://docs.comfy.org/tutorials/video/ltx/ltx-2-5
- Blender manual, Boids: https://docs.blender.org/manual/en/dev/physics/particles/emitter/physics/boids.html
