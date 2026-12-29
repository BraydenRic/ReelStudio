# `topcomment/` — Autonomous "Top Comment Creates Tomorrow's AI Video" Engine

Runs **100% in the cloud via GitHub Actions** (`.github/workflows/topcomment.yml`) — your PC does not need to be on.

## How It Works Daily
1. **Fetch & Rank (`comments.py`):** Reads yesterday's Reel comments via Meta's official Graph API (`GET /{media_id}/comments?fields=id,text,username,like_count,timestamp`), excludes our own handle/spam/prior winners, and sorts by highest likes (earliest breaks ties).
2. **0-Comment Fallback (`assets/waiting_room.mp4`):** On Day 1 (or any day with 0 valid comments), skips the video API completely (`$0`), stamps **"Day N · 0 Comments Yet"** onto the bored waiting-room robot loop, and posts it automatically.
3. **3-Layer Zero-Trust Security Firewall (`firewall.py`):**
   - **Layer 1 (Deterministic Pre-Filter):** Strips unicode/bidi/zero-width tricks and blocks prompt injections, API-key/secret probes, URL spam, and hard NSFW terms before any LLM sees the text.
   - **Layer 2 (Stateless Tool-Less Gemini Flash Judge):** Zero tools, zero shell/filesystem/env access; strict JSON output `{safe, injection_detected, visual_prompt, clean_display_quote}`. Fails closed on error.
   - **Layer 3 (Output Validator + `#2` Cascade):** Blocks secret-like tokens/URLs in output and falls back to `#2` most-liked comment if `#1` fails safety or is refused by the video model.
4. **Cloud Video Generation (`generator.py`):** Calls **`models/gemini-omni-1.2-flash`** (fallback: **`veo-3.1-fast-generate-preview`**) via `GEMINI_API_KEY` (funded by Google AI Ultra's included monthly Developer Program GenAI credits). Hard code circuit breaker caps generation at **max 2 attempts/day** + 22.5h cooldown.
5. **Zero-Injection Overlay & Publish (`compositor.py` + `pipeline.py`):** Renders the frosted-glass top-comment card purely as pixels via Pillow RGBA PNG (never passing untrusted text into ffmpeg filter strings or shell), composites BT.709 H.264 + normalized AAC, publishes to IG/FB via `reelpost.meta`, and auto-likes + auto-replies to the winning comment.

## Launch Checklist (When Ready to Go Live)
1. Claim your Google AI Ultra monthly Developer Program credits (`https://me.developers.google.com/benefits` → Google AI Studio API key) and set a hard daily quota (e.g. `5` requests/day) + `$50` budget alert in Google Cloud Console.
2. Add GitHub Secrets to this repo:
   - `GEMINI_API_KEY`
   - `TOPCOMMENT_IG_USER_ID`
   - `TOPCOMMENT_ACCESS_TOKEN` (Meta token with `instagram_basic`, `instagram_content_publish`, `instagram_manage_comments`, `instagram_manage_engagement`)
   - *(Optional Facebook mirror)* `TOPCOMMENT_FB_PAGE_ID`, `TOPCOMMENT_FB_PAGE_TOKEN`
3. Update `"handle"` and set `"enabled": true` in `topcomment/config.json`, push to `main`, and trigger **Actions → Top Comment AI Daily → `mode: now`** for Day 1!
