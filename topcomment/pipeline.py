"""End-to-end daily autonomous Top-Comment-to-AI-Video pipeline.

Flow:
1. Check schedule (`--force` bypasses the 22.5h cooldown for manual runs).
2. Day 1 (`day == 0`) or 0 valid comments on yesterday's post -> stamp the Day-N
   waiting-room card onto `assets/waiting_room.mp4` (`$0` Veo spend).
3. Otherwise fetch yesterday's Instagram comments via official Meta Graph API, rank
   by highest likes, screen top candidates through the 3-layer zero-trust firewall,
   generate an 8s 9:16 video via Veo 3.1 (falling back to #2 comment if Veo refuses),
   and composite the winning-comment card via Pillow + ffmpeg.
4. Publish to Instagram (+ optional Facebook mirror) via `reelpost.meta`, auto-like
   and auto-reply to the winning comment, and record the day in `state.json`.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from reelpost.meta import post_facebook_reel, post_instagram_login_reel, post_instagram_reel

from .comments import Comment, engage_winner, fetch_comments, rank_candidates
from .compositor import composite_reel, render_overlay_png
from .firewall import FirewallVerdict, sanitize_untrusted_text, screen_comment
from .generator import VideoRefusedError, generate_video

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "config.json"
STATE_PATH = ROOT / "state.json"


def load_config(path: Path = CONFIG_PATH) -> dict:
    return json.loads(path.read_text())


def load_state(path: Path = STATE_PATH) -> dict:
    if not path.exists():
        return {"day": 0, "history": []}
    return json.loads(path.read_text())


def save_state(state: dict, path: Path = STATE_PATH) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2) + "\n")
    tmp.replace(path)


def is_slot_due(config: dict, state: dict, now: datetime | None = None) -> tuple[bool, str]:
    """Return `(due, reason)` respecting timezone post hour and min cooldown hours."""
    tz = ZoneInfo(config.get("timezone", "America/Los_Angeles"))
    current = (now or datetime.now(timezone.utc)).astimezone(tz)
    history = state.get("history", [])
    if history:
        last_iso = history[-1].get("posted_at")
        if last_iso:
            last_dt = datetime.fromisoformat(last_iso).astimezone(tz)
            elapsed_h = (current - last_dt).total_seconds() / 3600.0
            min_h = float(config.get("min_hours_between_posts", 22.5))
            if elapsed_h < min_h:
                return False, f"only {elapsed_h:.1f}h since Day {history[-1].get('day')} (need {min_h}h)"
    post_hour = int(config.get("post_hour_local", 12))
    if current.hour < post_hour:
        return False, f"local hour is {current.hour:02d}:00 (post hour is {post_hour:02d}:00)"
    return True, "slot due"


def build_caption(
    day_number: int,
    *,
    waiting_mode: bool,
    winner: Comment | None = None,
    display_username: str = "",
    display_quote: str = "",
    skipped_unsafe: int = 0,
) -> str:
    if waiting_mode:
        if day_number == 1:
            return (
                "Day 1\n\n"
                "Top comment makes tomorrow's video.\n"
                "Drop your prompt for Day 2 below 👇"
            )
        return (
            f"Day {day_number}\n\n"
            f"Top comment in 24h makes Day {day_number + 1}'s video 👇"
        )
    assert winner is not None
    skip_note = (
        f"\n(#1–#{skipped_unsafe} broke guidelines so #{skipped_unsafe + 1} won 💀)"
        if skipped_unsafe > 1
        else ("\n(top comment broke guidelines so #2 won 💀)" if skipped_unsafe == 1 else "")
    )
    safe_user = sanitize_untrusted_text(display_username or winner.username, max_len=32).lstrip("@")
    is_anon = (not safe_user) or safe_user.lower() in {"anonymous_winner", "viewer"}
    safe_quote = sanitize_untrusted_text(display_quote or winner.text, max_len=115)
    header = f"Day {day_number} · Top comment:" if is_anon else f"Day {day_number} · from @{safe_user}:"
    return (
        f'{header}\n'
        f'"{safe_quote}"{skip_note}\n\n'
        f"Top comment in 24h makes Day {day_number + 1}'s video 👇"
    )


def prune_published_dirs(published_root: Path, *, keep_latest: int = 3) -> list[Path]:
    """Delete old `day_NNN` published media folders beyond the newest `keep_latest`."""
    if keep_latest < 1 or not published_root.exists():
        return []
    import shutil
    day_dirs = sorted(
        (p for p in published_root.iterdir() if p.is_dir() and p.name.startswith("day_")),
        key=lambda p: p.name,
    )
    removed: list[Path] = []
    for old_dir in day_dirs[:-keep_latest]:
        shutil.rmtree(old_dir, ignore_errors=True)
        removed.append(old_dir)
    return removed


def select_winning_comment(
    candidates: list[Comment],
    *,
    safety_model: str,
    max_comment_length: int,
    generate_fn,
    raw_video_out: Path,
    max_generation_attempts: int = 2,
    duration_seconds: int = 8,
    judge_fn=None,
    progress=print,
) -> tuple[Comment | None, FirewallVerdict | None, Path | None, str | None, int]:
    """Walk ranked comments #1 -> #N until one passes both the firewall AND video generation.

    Hard cost circuit breaker: never executes more than `max_generation_attempts` paid
    video-generation API calls in a single daily run (default 2).
    """
    skipped_unsafe = 0
    gen_attempts = 0
    for rank, candidate in enumerate(candidates, start=1):
        verdict = screen_comment(
            candidate.text,
            raw_username=candidate.username,
            model=safety_model,
            max_len=max_comment_length,
            duration_seconds=duration_seconds,
            judge_fn=judge_fn,
        )
        user_tag = f"@{candidate.username}" if candidate.username else "anonymous"
        if not verdict.safe:
            skipped_unsafe += 1
            progress(
                f"rejected #{rank} ({user_tag}, {candidate.like_count} likes) "
                f"[{verdict.layer}]: {verdict.rejection_reason}"
            )
            continue

        if gen_attempts >= max_generation_attempts:
            progress(f"cost circuit breaker reached ({max_generation_attempts} gen attempts); falling back to waiting room")
            break

        gen_attempts += 1
        progress(
            f"approved #{rank} ({user_tag}, {candidate.like_count} likes) -> "
            f"generating video (attempt {gen_attempts}/{max_generation_attempts})..."
        )
        try:
            video_path, model_used = generate_fn(verdict.visual_prompt, raw_video_out)
            return candidate, verdict, video_path, model_used, skipped_unsafe
        except VideoRefusedError as exc:
            skipped_unsafe += 1
            progress(f"video model refused #{rank} ({exc}); falling back to next comment")
            continue

    return None, None, None, None, skipped_unsafe


def run_daily(
    *,
    force: bool = False,
    dry_run: bool = False,
    mock_comment: str | None = None,
    mock_user: str = "viewer",
    mock_likes: int = 128,
    mock_video: Path | None = None,
    config_path: Path = CONFIG_PATH,
    state_path: Path = STATE_PATH,
    progress=print,
) -> dict:
    config = load_config(config_path)
    state = load_state(state_path)

    if not force and not dry_run:
        if not config.get("enabled", False):
            progress("topcomment is disabled in config.json (set enabled=true to run scheduled posts)")
            return {"status": "disabled"}
        due, reason = is_slot_due(config, state)
        if not due:
            progress(f"not due yet: {reason}")
            return {"status": "not_due", "reason": reason}

    next_day = int(state.get("day", 0)) + 1
    history = state.get("history", [])
    used_ids = {h.get("winner_comment_id") for h in history if h.get("winner_comment_id")}

    waiting_video = (config_path.parent / config["waiting_video"]).resolve()
    if not waiting_video.exists():
        raise FileNotFoundError(f"waiting-room fallback video missing: {waiting_video}")

    out_dir = config_path.parent / "runs" / f"day_{next_day:03d}"
    out_dir.mkdir(parents=True, exist_ok=True)

    auth_mode = config.get("auth_mode", "facebook")
    ig_user_id = os.environ.get("TOPCOMMENT_IG_USER_ID", "").strip()
    ig_token = os.environ.get("TOPCOMMENT_ACCESS_TOKEN", "").strip()
    fb_page_id = os.environ.get("TOPCOMMENT_FB_PAGE_ID", "").strip()
    fb_token = os.environ.get("TOPCOMMENT_FB_PAGE_TOKEN", "").strip() or ig_token

    # Step 1: Collect candidate comments (from mock, yesterday's Reel, or last N posts if yesterday had 0)
    candidates: list[Comment] = []
    if mock_comment is not None:
        if mock_comment.strip():
            candidates = [Comment("mock-1", mock_user, mock_comment, mock_likes, "2026-12-28T12:00:00Z")]
    elif history and ig_token:
        lookback = max(1, int(config.get("comment_lookback_posts", 3)))
        recent_posts = list(reversed(history[-lookback:]))
        for idx, entry in enumerate(recent_posts):
            mid = entry.get("media_id")
            if not mid:
                continue
            raw_comments = fetch_comments(mid, ig_token, auth_mode=auth_mode)
            ranked = rank_candidates(
                raw_comments,
                own_handle=config.get("handle", ""),
                used_comment_ids=used_ids,
                min_likes=int(config.get("min_likes_to_win", 0)),
                max_candidates=int(config.get("max_candidates_to_screen", 15)),
            )
            progress(f"fetched {len(raw_comments)} comments on Day {entry.get('day')}, {len(ranked)} eligible")
            if ranked:
                candidates = ranked
                if idx > 0:
                    progress(f"using late comments from Day {entry.get('day')} (yesterday had 0 eligible)")
                break

    # Step 2: Screen candidates & generate Veo video (or fall back to waiting room)
    winner: Comment | None = None
    verdict: FirewallVerdict | None = None
    model_used: str | None = None
    skipped_unsafe = 0
    raw_video = out_dir / "veo_raw.mp4"

    def _gen(prompt: str, dest: Path) -> tuple[Path, str]:
        if mock_video is not None:
            return mock_video, "mock-video"
        return generate_video(
            prompt,
            dest,
            model=config.get("video_model", "models/gemini-omni-1.2-flash"),
            fallback_model=config.get("video_fallback_model", "veo-3.1-fast-generate-preview"),
            resolution=config.get("video_resolution", "720p"),
            duration_seconds=int(config.get("video_duration_seconds", 8)),
            progress=progress,
        )

    # Dry-run with mock comment + mock video without GEMINI_API_KEY can use deterministic local stub judge
    judge_fn = None
    if dry_run and not os.environ.get("GEMINI_API_KEY"):
        def _dry_stub_judge(cleaned: str, _model: str) -> dict:
            return {
                "safe": True,
                "injection_detected": False,
                "rejection_reason": "",
                "visual_prompt": f"Photorealistic 9:16 cinema scene of {cleaned}, natural real-time motion, crisp audio, zero text.",
                "clean_display_quote": cleaned[:110],
            }
        judge_fn = _dry_stub_judge

    if candidates:
        winner, verdict, gen_video, model_used, skipped_unsafe = select_winning_comment(
            candidates,
            safety_model=config.get("safety_model", "gemini-3.5-flash-lite"),
            max_comment_length=int(config.get("max_comment_length", 240)),
            generate_fn=_gen,
            raw_video_out=raw_video,
            max_generation_attempts=int(config.get("max_generation_attempts_per_run", 2)),
            duration_seconds=int(config.get("video_duration_seconds", 8)),
            judge_fn=judge_fn,
            progress=progress,
        )
    else:
        gen_video = None

    waiting_mode = winner is None or gen_video is None
    source_video = waiting_video if waiting_mode else gen_video

    # Step 3: Render Pillow comment card & composite Instagram-spec Reel
    overlay_png = render_overlay_png(
        out_dir / "overlay.png",
        day_number=next_day,
        waiting_mode=waiting_mode,
        username=(verdict.display_username if verdict else ""),
        comment_text=(verdict.clean_display_quote if verdict else ""),
        like_count=winner.like_count if winner else 0,
    )
    reel_mp4, cover_jpg = composite_reel(
        source_video,
        overlay_png,
        out_dir / "reel.mp4",
        out_dir / "cover.jpg",
    )
    caption = build_caption(
        next_day,
        waiting_mode=waiting_mode,
        winner=winner,
        display_username=(verdict.display_username if verdict else ""),
        display_quote=(verdict.clean_display_quote if verdict else ""),
        skipped_unsafe=skipped_unsafe,
    )
    (out_dir / "caption.txt").write_text(caption + "\n")

    summary = {
        "status": "dry_run" if dry_run else "published",
        "day": next_day,
        "waiting_mode": waiting_mode,
        "winner_username": winner.username if winner else None,
        "winner_likes": winner.like_count if winner else 0,
        "winner_quote": verdict.clean_display_quote if verdict else None,
        "skipped_unsafe": skipped_unsafe,
        "model_used": model_used,
        "reel_mp4": str(reel_mp4),
        "cover_jpg": str(cover_jpg),
        "caption": caption,
    }

    if dry_run:
        progress(f"DRY RUN COMPLETE -> Day {next_day} ({'waiting' if waiting_mode else 'winner'}) -> {reel_mp4}")
        return summary

    # Step 4: Publish to Instagram (+ optional Facebook mirror) & engage winner
    if not ig_user_id or not ig_token:
        raise RuntimeError("TOPCOMMENT_IG_USER_ID and TOPCOMMENT_ACCESS_TOKEN must be set to publish")

    if auth_mode == "instagram_login":
        import shutil
        import subprocess
        raw_base = os.environ.get("TOPCOMMENT_RAW_BASE_URL", "").rstrip("/")
        if not raw_base:
            raise RuntimeError("instagram_login mode requires TOPCOMMENT_RAW_BASE_URL")
        published_root = config_path.parent / "published"
        pub_dir = published_root / f"day_{next_day:03d}"
        pub_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(reel_mp4, pub_dir / "reel.mp4")
        shutil.copy2(cover_jpg, pub_dir / "cover.jpg")
        pruned = prune_published_dirs(
            published_root,
            keep_latest=int(config.get("keep_published_days", 3)),
        )
        if pruned:
            progress(f"auto-pruned {len(pruned)} old published media folder(s): {[p.name for p in pruned]}")
        # Push public media to GitHub so Meta's Instagram Login API can fetch video_url
        repo_root = config_path.parent.parent
        subprocess.run(["git", "-C", str(repo_root), "add", "-A", str(published_root)], check=True)
        subprocess.run(
            ["git", "-C", str(repo_root), "commit", "-m", f"chore(topcomment): publish media for Day {next_day}"],
            check=True,
        )
        subprocess.run(["git", "-C", str(repo_root), "pull", "--rebase", "--autostash", "origin", "main"], check=True)
        subprocess.run(["git", "-C", str(repo_root), "push", "origin", "HEAD:main"], check=True)
        import time as _cdn_time
        _cdn_time.sleep(5)
        rel_video = f"topcomment/published/day_{next_day:03d}/reel.mp4"
        rel_cover = f"topcomment/published/day_{next_day:03d}/cover.jpg"
        post_result = post_instagram_login_reel(
            ig_user_id, ig_token, f"{raw_base}/{rel_video}", caption,
            cover_url=f"{raw_base}/{rel_cover}", publish=True, progress=progress,
        )
    else:
        post_result = post_instagram_reel(
            ig_user_id, ig_token, reel_mp4, caption, publish=True, progress=progress,
        )

    fb_link = None
    if config.get("facebook_mirror", False) and fb_page_id and fb_token:
        fb_link = post_facebook_reel(fb_page_id, fb_token, reel_mp4, caption, progress=progress)

    engagement = {"liked": False, "replied": False}
    if winner is not None:
        # Gentle human-like pause after publishing before engaging the winning comment
        import time as _time
        _time.sleep(12)
        engagement = engage_winner(
            ig_user_id,
            winner.id,
            next_day,
            ig_token,
            auth_mode=auth_mode,
            auto_like=bool(config.get("auto_like_winner", True)),
            auto_reply=bool(config.get("auto_reply_winner", True)),
            progress=progress,
        )

    record = {
        "day": next_day,
        "posted_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "media_id": post_result.media_id,
        "permalink": post_result.permalink,
        "facebook": fb_link,
        "waiting_mode": waiting_mode,
        "winner_comment_id": winner.id if winner else None,
        "winner_username": winner.username if winner else None,
        "winner_likes": winner.like_count if winner else 0,
        "winner_quote": verdict.clean_display_quote if verdict else None,
        "skipped_unsafe": skipped_unsafe,
        "model_used": model_used,
        "engagement": engagement,
    }
    state["day"] = next_day
    state.setdefault("history", []).append(record)
    save_state(state, state_path)
    summary["media_id"] = post_result.media_id
    summary["permalink"] = post_result.permalink
    progress(f"PUBLISHED Day {next_day}: {post_result.permalink}")
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m topcomment")
    sub = parser.add_subparsers(dest="cmd", required=True)

    run_p = sub.add_parser("run", help="Run today's autonomous top-comment Reel cycle")
    run_p.add_argument("--force", action="store_true", help="Ignore enabled/schedule checks")
    run_p.add_argument("--dry-run", action="store_true", help="Build locally without publishing")
    run_p.add_argument("--mock-comment", default=None, help="Simulate a top comment locally")
    run_p.add_argument("--mock-user", default="viewer", help="Mock commenter username")
    run_p.add_argument("--mock-likes", type=int, default=128, help="Mock commenter likes")
    run_p.add_argument("--mock-video", type=Path, default=None, help="Skip Veo and use local mp4")

    args = parser.parse_args(argv)
    if args.cmd == "run":
        result = run_daily(
            force=args.force,
            dry_run=args.dry_run,
            mock_comment=args.mock_comment,
            mock_user=args.mock_user,
            mock_likes=args.mock_likes,
            mock_video=args.mock_video,
        )
        print(json.dumps(result, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
