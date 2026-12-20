#!/usr/bin/env python3
"""Collect live Instagram stats + full 10-account queue & calendar snapshot for the Studio Dashboard.

Works both:
  - In GitHub Actions (.github/workflows/stats-sync.yml) with all 10 account secrets in env
  - Locally (offline queue/history mode, or with any available local tokens)

Writes clean, secret-free JSON to:
  - stats/dashboard-data.json        (latest unified payload read by the Next.js dashboard)
  - stats/daily/YYYY-MM-DD.json      (daily account totals snapshot for growth trend charts)
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
PT = ZoneInfo("America/Los_Angeles")
FB_GRAPH = "https://graph.facebook.com/v27.0"
IG_GRAPH = "https://graph.instagram.com/v26.0"


def _load_git_files() -> set[str]:
    try:
        out = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL)
        return {line.strip() for line in out.splitlines() if line.strip()}
    except Exception:
        return set()


GIT_FILES: set[str] = _load_git_files()


def repo_file_exists(rel: str) -> bool:
    return (ROOT / rel).exists() or rel in GIT_FILES


def list_folder_names(rel_parent: str) -> list[str]:
    names: set[str] = set()
    disk_dir = ROOT / rel_parent
    if disk_dir.exists():
        for d in disk_dir.iterdir():
            if d.is_dir() and not d.name.startswith("."):
                names.add(d.name)
    prefix = rel_parent.rstrip("/") + "/"
    for f in GIT_FILES:
        if f.startswith(prefix):
            rest = f[len(prefix):]
            if "/" in rest:
                sub = rest.split("/", 1)[0]
                if sub and not sub.startswith("."):
                    names.add(sub)
    return sorted(names, key=lambda name: natural_key(name))

REEL_METRICS = [
    "views",
    "reach",
    "likes",
    "comments",
    "shares",
    "saved",
    "total_interactions",
    "ig_reels_avg_watch_time",
    "ig_reels_video_view_total_time",
]

# All 10 managed video accounts with curated display metadata & accent colors
ACCOUNT_DEFS = [
    {
        "id": "samestreet",
        "name": "The Same Street",
        "handle": "@the.same.street",
        "niche": "Uniform Dreamcore",
        "accent": "#34D399",  # emerald mint
        "api": "facebook",
        "id_env": "SAMESTREET_IG_USER_ID",
        "token_env": "SAMESTREET_FB_PAGE_TOKEN",
        "kind": "reelpost",
    },
    {
        "id": "softspots",
        "name": "Soft Spots",
        "handle": "@softspots3",
        "niche": "Cozy Animated Rooms",
        "accent": "#FBBF24",  # warm amber
        "api": "facebook",
        "id_env": "SOFTSPOTS_IG_USER_ID",
        "token_env": "SOFTSPOTS_FB_PAGE_TOKEN",
        "kind": "softspots",
    },
    {
        "id": "offbeatzoo",
        "name": "Offbeat Zoo",
        "handle": "@offbeat.zoo",
        "niche": "Satisfying Macro ASMR",
        "accent": "#22D3EE",  # electric cyan
        "api": "instagram",
        "id_env": "IG_USER_ID_ISLAM",
        "token_env": "IG_ACCESS_TOKEN_ISLAM",
        "kind": "reelpost",
    },
    {
        "id": "pastthehill",
        "name": "Past The Hill",
        "handle": "@past.the.hill",
        "niche": "Skyward Dreamcore",
        "accent": "#38BDF8",  # sky blue
        "api": "instagram",
        "id_env": "IG_USER_ID_HINDUISM",
        "token_env": "IG_ACCESS_TOKEN_HINDUISM",
        "kind": "reelpost",
    },
    {
        "id": "neverplaces",
        "name": "Never Places",
        "handle": "@never.places",
        "niche": "Liminal Coastal Waters",
        "accent": "#2DD4BF",  # ocean teal
        "api": "facebook",
        "id_env": "NEVERPLACES_IG_USER_ID",
        "token_env": "NEVERPLACES_FB_PAGE_TOKEN",
        "kind": "reelpost",
    },
    {
        "id": "nearunreal",
        "name": "Near Unreal",
        "handle": "@near.unreal",
        "niche": "Year-2500 Solarpunk",
        "accent": "#818CF8",  # periwinkle indigo
        "api": "instagram",
        "id_env": "IG_USER_ID_NEARUNREAL",
        "token_env": "IG_ACCESS_TOKEN_NEARUNREAL",
        "kind": "reelpost",
    },
    {
        "id": "unmadeframes",
        "name": "Unmade Frames",
        "handle": "@unmade.frames",
        "niche": "1980s Retrofuturism",
        "accent": "#FB7185",  # coral rose
        "api": "instagram",
        "id_env": "IG_USER_ID_UNMADEFRAMES",
        "token_env": "IG_ACCESS_TOKEN_UNMADEFRAMES",
        "kind": "reelpost",
    },
    {
        "id": "endlessplace",
        "name": "The Endless Place",
        "handle": "@the.endless.place",
        "niche": "Megalophobia Dreamcore",
        "accent": "#C084FC",  # soft lavender
        "api": "facebook",
        "id_env": "ENDLESSPLACE_IG_USER_ID",
        "token_env": "ENDLESSPLACE_FB_PAGE_TOKEN",
        "kind": "reelpost",
    },
    {
        "id": "88chimes",
        "name": "88 Chimes",
        "handle": "@88chimes",
        "niche": "60fps Blender Physics",
        "accent": "#F59E0B",  # champagne gold
        "api": "facebook",
        "id_env": "CHIMES88_IG_USER_ID",
        "token_env": "CHIMES88_FB_PAGE_TOKEN",
        "kind": "reelpost",
    },
    {
        "id": "feralfootwork",
        "name": "Feral Footwork",
        "handle": "@feral.footwork",
        "niche": "Parked / Experimental",
        "accent": "#94A3B8",  # cool slate
        "api": "instagram",
        "id_env": "IG_USER_ID_CHRISTIANITY",
        "token_env": "IG_ACCESS_TOKEN_CHRISTIANITY",
        "kind": "reelpost",
    },
]


def api_get(base_url: str, path: str, token: str, **params) -> dict:
    params["access_token"] = token
    url = f"{base_url}/{path.lstrip('/')}?{urllib.parse.urlencode(params)}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "studio-dashboard-sync/1.0"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode("utf-8") or "{}")
        except Exception:
            return {"error": {"message": f"HTTP {e.code}"}}
    except Exception as e:
        return {"error": {"message": str(e)}}


def load_historical_insights() -> dict[tuple[str, str], dict]:
    """Load the latest valid per-reel insights from existing stats/2026-*.json snapshots as fallback."""
    out: dict[tuple[str, str], dict] = {}
    stats_dir = ROOT / "stats"
    if not stats_dir.exists():
        return out
    for snap in sorted(stats_dir.glob("2026-*.json")):
        try:
            data = json.loads(snap.read_text())
        except Exception:
            continue
        if not isinstance(data, dict):
            continue
        for acct_id, rows in data.items():
            if not isinstance(rows, list):
                continue
            for r in rows:
                if not isinstance(r, dict) or "error" in r:
                    continue
                folder = r.get("folder")
                if folder:
                    out[(acct_id, folder)] = r
    return out


def natural_key(name: str) -> list:
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", name)]


def read_caption(folder: Path, default_caption: str = "") -> str:
    cap = folder / "caption.txt"
    if cap.exists():
        txt = cap.read_text(encoding="utf-8", errors="ignore").strip()
        if txt:
            return txt
    return default_caption.strip()


def infer_format(acct_id: str, folder: Path, meta_name: str) -> str:
    mf = folder / "made-from.json"
    if mf.exists():
        try:
            raw = mf.read_text().lower()
            if "beat-cut" in raw or "beats.json" in raw:
                return "Beat-Cut"
            if "animated" in raw:
                return "Animated"
        except Exception:
            pass
    if acct_id == "softspots":
        if meta_name.startswith(("17a", "17b", "17c", "17d", "17e", "17f", "17g", "17h")):
            return "Bestie Animated"
        if meta_name.startswith("17i") or (meta_name[:2].isdigit() and int(meta_name[:2]) >= 19):
            return "V2 6-Room Animated"
        return "Legacy Static"
    if acct_id == "88chimes":
        return "Blender 3D"
    if acct_id == "offbeatzoo":
        n = int(meta_name) if meta_name.isdigit() else 0
        if n <= 2:
            return "Legacy Dance"
        return "Macro ASMR"
    return "Animated"


def fetch_profile(adef: dict, ig_id: str, token: str) -> dict:
    if not token:
        return {}
    if adef["api"] == "instagram":
        res = api_get(
            IG_GRAPH,
            "me",
            token,
            fields="id,username,name,followers_count,follows_count,media_count,profile_picture_url",
        )
    else:
        if not ig_id:
            return {}
        res = api_get(
            FB_GRAPH,
            ig_id,
            token,
            fields="id,username,name,followers_count,follows_count,media_count,profile_picture_url",
        )
    if "error" in res:
        return {"profile_error": res["error"].get("message", "unknown")}
    return {
        "followers": res.get("followers_count"),
        "following": res.get("follows_count"),
        "media_count": res.get("media_count"),
        "profile_picture_url": res.get("profile_picture_url"),
        "live_username": res.get("username"),
    }


def fetch_media_metrics(adef: dict, media_id: str, token: str) -> dict:
    if not token or not media_id:
        return {}
    base = IG_GRAPH if adef["api"] == "instagram" else FB_GRAPH
    out: dict = {}

    # 1. Basic media object (almost always permitted even on publish-only tokens)
    basic = api_get(base, media_id, token, fields="like_count,comments_count,timestamp,permalink,thumbnail_url")
    if "error" not in basic:
        if basic.get("like_count") is not None:
            out["likes"] = int(basic["like_count"])
        if basic.get("comments_count") is not None:
            out["comments"] = int(basic["comments_count"])
        if basic.get("thumbnail_url"):
            out["thumbnail_url"] = basic["thumbnail_url"]
        out["live_basic"] = True

    # 2. Full Reel Insights (views, reach, shares, saved, avg watch time)
    ins = api_get(base, f"{media_id}/insights", token, metric=",".join(REEL_METRICS))
    if "data" in ins and isinstance(ins["data"], list):
        for item in ins["data"]:
            name = item.get("name")
            vals = item.get("values") or []
            if name and vals and isinstance(vals[0], dict) and vals[0].get("value") is not None:
                out[name] = vals[0]["value"]
        out["live_insights"] = True
    elif adef["api"] == "facebook":
        # Try optional FB_INSIGHTS_TOKEN if configured in GitHub Secrets or local env
        fb_ins_tok = os.environ.get("FB_INSIGHTS_TOKEN", "").strip()
        if fb_ins_tok:
            ins2 = api_get(FB_GRAPH, f"{media_id}/insights", fb_ins_tok, metric=",".join(REEL_METRICS))
            if "data" in ins2 and isinstance(ins2["data"], list):
                for item in ins2["data"]:
                    name = item.get("name")
                    vals = item.get("values") or []
                    if name and vals and isinstance(vals[0], dict) and vals[0].get("value") is not None:
                        out[name] = vals[0]["value"]
                out["live_insights"] = True
    return out


def compute_softspots_upcoming(acct_dir: Path, acct_cfg: dict, posted_folders: set[str], now_pt: datetime) -> list[dict]:
    scenes_dir = acct_dir / "scenes"
    sched = acct_cfg.get("schedule") or acct_cfg.get("posting", {}).get("schedule", {})
    times = sched.get("post_times", ["12:00", "19:00"])
    ready_names = [n for n in list_folder_names("softspots/scenes") if n not in posted_folders]
    ready_dirs = [scenes_dir / n for n in ready_names]
    if not ready_dirs:
        return []

    # Generate upcoming slots starting from today's next unpassed slot
    upcoming_slots: list[datetime] = []
    day = now_pt.date()
    while len(upcoming_slots) < len(ready_dirs):
        for t in times:
            hh, mm = map(int, t.split(":"))
            dt = datetime(day.year, day.month, day.day, hh, mm, tzinfo=PT)
            if dt > now_pt - timedelta(minutes=15):
                upcoming_slots.append(dt)
                if len(upcoming_slots) >= len(ready_dirs):
                    break
        day += timedelta(days=1)

    items = []
    for folder, slot_dt in zip(ready_dirs, upcoming_slots):
        items.append({
            "account_id": "softspots",
            "folder": folder.name,
            "scheduled_at": slot_dt.isoformat(),
            "date_pt": slot_dt.strftime("%Y-%m-%d"),
            "time_pt": slot_dt.strftime("%H:%M"),
            "caption": read_caption(folder, acct_cfg.get("posting", {}).get("caption", "")),
            "format": infer_format("softspots", folder, folder.name),
            "has_video": repo_file_exists(f"softspots/scenes/{folder.name}/reel.mp4"),
            "cover_rel": None,
        })
    return items


def compute_reelpost_upcoming(adef: dict, acct_dir: Path, acct_cfg: dict, posted_folders: set[str], now_pt: datetime) -> list[dict]:
    posting = acct_cfg.get("posting", {})
    reels_folder = posting.get("reels_folder", "reels")
    reels_dir = acct_dir / reels_folder
    sched = posting.get("schedule", {})
    times = sched.get("post_times", ["12:00"])
    default_cap = posting.get("caption", "")
    ready_names = [n for n in list_folder_names(f"{adef['id']}/{reels_folder}") if n not in posted_folders]
    ready_dirs = [reels_dir / n for n in ready_names]
    if not ready_dirs:
        return []

    items = []
    cursor_dt = now_pt
    for folder in ready_dirs:
        pj_path = folder / "post.json"
        pj = json.loads(pj_path.read_text()) if pj_path.exists() else {}
        nb = pj.get("not_before")
        slot_dt = None
        if nb:
            try:
                parsed = datetime.fromisoformat(nb)
                slot_dt = parsed.replace(tzinfo=PT) if parsed.tzinfo is None else parsed.astimezone(PT)
            except Exception:
                slot_dt = None
        if slot_dt is None:
            # Find next schedule slot after cursor_dt
            day = cursor_dt.date()
            found = None
            while found is None:
                for t in times:
                    hh, mm = map(int, t.split(":"))
                    cand = datetime(day.year, day.month, day.day, hh, mm, tzinfo=PT)
                    if cand > cursor_dt:
                        found = cand
                        break
                day += timedelta(days=1)
            slot_dt = found
        cursor_dt = max(cursor_dt, slot_dt + timedelta(minutes=1))

        rel_base = f"{adef['id']}/{reels_folder}/{folder.name}"
        cover_rel = f"{rel_base}/cover.jpg" if repo_file_exists(f"{rel_base}/cover.jpg") else None

        items.append({
            "account_id": adef["id"],
            "folder": folder.name,
            "scheduled_at": slot_dt.isoformat(),
            "date_pt": slot_dt.strftime("%Y-%m-%d"),
            "time_pt": slot_dt.strftime("%H:%M"),
            "caption": read_caption(folder, default_cap),
            "format": infer_format(adef["id"], folder, folder.name),
            "has_video": any(
                repo_file_exists(f"{rel_base}/{fn}")
                for fn in ("reel.mp4", "reel-main.mp4", "reel-heavens.mp4")
            ),
            "cover_rel": cover_rel,
        })
    return items


def load_tiktok_queue() -> dict:
    p = ROOT / "stats" / "tiktok-queue.json"
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text()).get("accounts", {})
    except Exception:
        return {}


def fetch_tiktok_public_stats(handle: str) -> dict:
    if not handle:
        return {}
    clean = handle.lstrip("@").strip()
    url = f"https://www.tiktok.com/@{clean}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        },
    )
    try:
        html = urllib.request.urlopen(req, timeout=12).read().decode("utf-8", "ignore")
        m = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', html)
        if not m:
            return {}
        data = json.loads(m.group(1))
        st = data.get("__DEFAULT_SCOPE__", {}).get("webapp.user-detail", {}).get("userInfo", {}).get("stats", {})
        if not st:
            return {}
        return {
            "followers": int(st.get("followerCount", 0)),
            "likes": int(st.get("heartCount", 0)),
            "videos": int(st.get("videoCount", 0)),
        }
    except Exception:
        return {}


def compute_tiktok_status(
    aid: str,
    tt_map: dict,
    upcoming: list[dict],
    today_pt: str,
    prev_tt: dict | None = None,
) -> tuple[dict, list[dict]]:
    cfg = tt_map.get(aid) or {}
    tt_enabled = bool(cfg.get("enabled", False))
    handle = str(cfg.get("handle", "")).strip()
    method = str(cfg.get("method", "none"))
    synced_through = cfg.get("synced_through")
    synced_set = set(cfg.get("synced_folders") or [])
    note = str(cfg.get("note", ""))

    enriched = []
    behind_count = 0
    for item in upcoming:
        if not tt_enabled:
            tt_synced = None
        else:
            tt_synced = item["folder"] in synced_set
            if not tt_synced:
                behind_count += 1
        enriched.append({**item, "tiktok_synced": tt_synced})

    if not tt_enabled:
        status = "ig_only"
    elif behind_count == 0:
        status = "synced"
    elif synced_through and synced_through <= today_pt:
        status = "empty"
    else:
        status = "behind"

    live_tt = fetch_tiktok_public_stats(handle) if (tt_enabled and handle) else {}
    prev_tt = prev_tt or {}
    tt_followers = live_tt.get("followers", prev_tt.get("followers"))
    tt_likes = live_tt.get("likes", prev_tt.get("likes"))
    tt_videos = live_tt.get("videos", prev_tt.get("videos"))

    return (
        {
            "enabled": tt_enabled,
            "handle": f"@{handle}" if handle else None,
            "status": status,
            "method": method,
            "behind_count": behind_count,
            "synced_through": synced_through,
            "note": note,
            "followers": tt_followers if tt_enabled else None,
            "likes": tt_likes if tt_enabled else None,
            "videos": tt_videos if tt_enabled else None,
        },
        enriched,
    )


def build_dashboard_data() -> dict:
    now_utc = datetime.now(timezone.utc)
    now_pt = now_utc.astimezone(PT)
    today_pt_str = now_pt.strftime("%Y-%m-%d")
    historical = load_historical_insights()
    tiktok_map = load_tiktok_queue()

    # Preserve last live-synced metrics if running locally without API tokens
    prev_path = ROOT / "stats" / "dashboard-data.json"
    prev_accounts: dict[str, dict] = {}
    prev_reels: dict[str, dict] = {}
    if prev_path.exists():
        try:
            prev_raw = json.loads(prev_path.read_text())
            for a in prev_raw.get("accounts", []):
                prev_accounts[a["id"]] = a
            for r in prev_raw.get("reels", []):
                prev_reels[r["id"]] = r
        except Exception:
            pass

    accounts_out = []
    all_reels_out = []
    all_upcoming_out = []
    live_accounts_synced = 0

    for adef in ACCOUNT_DEFS:
        aid = adef["id"]
        acct_dir = ROOT / aid
        acct_cfg = json.loads((acct_dir / "account.json").read_text()) if (acct_dir / "account.json").exists() else {}
        posting_cfg = acct_cfg.get("posting", {})
        enabled = bool(posting_cfg.get("enabled", True))
        sched_cfg = posting_cfg.get("schedule") or acct_cfg.get("schedule") or {}
        post_times = sched_cfg.get("post_times", ["12:00"])
        posts_per_day = max(1, len(post_times))

        state_path = acct_dir / "state.json"
        posted_list = json.loads(state_path.read_text()).get("posted", []) if state_path.exists() else []
        posted_folders = {p.get("folder", "") for p in posted_list}

        ig_id = os.environ.get(adef["id_env"], "").strip()
        token = os.environ.get(adef["token_env"], "").strip()

        profile = fetch_profile(adef, ig_id, token) if token else {}
        if not token and aid in prev_accounts and prev_accounts[aid].get("followers") is not None:
            pa = prev_accounts[aid]
            profile = {
                "followers": pa.get("followers"),
                "following": pa.get("following"),
                "media_count": pa.get("media_count"),
                "profile_picture_url": pa.get("profile_picture_url"),
            }
        if profile and "profile_error" not in profile:
            live_accounts_synced += 1

        # Fetch per-Reel stats (most recent 35 per account to stay fast and under API limits)
        reels_dir_name = "scenes" if adef["kind"] == "softspots" else posting_cfg.get("reels_folder", "reels")
        acct_views = 0
        acct_reach = 0
        acct_likes = 0
        acct_comments = 0
        acct_shares = 0
        acct_saves = 0
        watch_times_ms = []
        insights_reels_count = 0
        live_basic_count = 0

        for idx, p in enumerate(posted_list):
            folder_name = p.get("folder", "")
            media_id = p.get("media_id", "")
            folder_path = acct_dir / reels_dir_name / folder_name

            live = fetch_media_metrics(adef, media_id, token) if (token and media_id and idx >= max(0, len(posted_list) - 35)) else {}
            hist = historical.get((aid, folder_name), {})
            prev_r = prev_reels.get(f"{aid}:{folder_name}", {}) if not token else {}

            # Merge live over previous cached live metrics / historical fallback
            views = live.get("views", prev_r.get("views") if prev_r.get("views") is not None else hist.get("views"))
            reach = live.get("reach", prev_r.get("reach") if prev_r.get("reach") is not None else hist.get("reach"))
            likes = live.get("likes", prev_r.get("likes") if prev_r.get("likes") is not None else hist.get("likes"))
            comments = live.get("comments", prev_r.get("comments") if prev_r.get("comments") is not None else hist.get("comments"))
            shares = live.get("shares", prev_r.get("shares") if prev_r.get("shares") is not None else hist.get("shares"))
            saved = live.get("saved", prev_r.get("saved") if prev_r.get("saved") is not None else hist.get("saved"))
            prev_watch_ms = prev_r.get("avg_watch_sec") * 1000.0 if prev_r.get("avg_watch_sec") else None
            avg_watch_ms = live.get("ig_reels_avg_watch_time", prev_watch_ms if prev_watch_ms is not None else hist.get("ig_reels_avg_watch_time"))
            prev_total_ms = prev_r.get("total_watch_min") * 60000.0 if prev_r.get("total_watch_min") else None
            total_watch_ms = live.get("ig_reels_video_view_total_time", prev_total_ms if prev_total_ms is not None else hist.get("ig_reels_video_view_total_time"))

            if live.get("live_insights"):
                insights_reels_count += 1
            if live.get("live_basic"):
                live_basic_count += 1

            v_int = int(views) if views is not None else 0
            r_int = int(reach) if reach is not None else 0
            l_int = int(likes) if likes is not None else 0
            c_int = int(comments) if comments is not None else 0
            sh_int = int(shares) if shares is not None else 0
            sv_int = int(saved) if saved is not None else 0

            acct_views += v_int
            acct_reach += r_int
            acct_likes += l_int
            acct_comments += c_int
            acct_shares += sh_int
            acct_saves += sv_int
            if avg_watch_ms and avg_watch_ms > 0:
                watch_times_ms.append(float(avg_watch_ms))

            denom = r_int if r_int > 0 else v_int
            like_rate = round((l_int / denom) * 100.0, 2) if denom > 0 else None
            share_rate = round((sh_int / denom) * 100.0, 2) if denom > 0 else None
            save_rate = round((sv_int / denom) * 100.0, 2) if denom > 0 else None

            cover_rel = None
            if (folder_path / "cover.jpg").exists():
                cover_rel = f"{aid}/{reels_dir_name}/{folder_name}/cover.jpg"

            all_reels_out.append({
                "id": f"{aid}:{folder_name}",
                "account_id": aid,
                "account_name": adef["name"],
                "handle": adef["handle"],
                "accent": adef["accent"],
                "folder": folder_name,
                "media_id": media_id,
                "posted_at": p.get("posted_at"),
                "permalink": p.get("permalink"),
                "caption": read_caption(folder_path, posting_cfg.get("caption", "")),
                "format": infer_format(aid, folder_path, folder_name),
                "views": views,
                "reach": reach,
                "likes": likes,
                "comments": comments,
                "shares": shares,
                "saved": saved,
                "avg_watch_sec": round(avg_watch_ms / 1000.0, 2) if avg_watch_ms else None,
                "total_watch_min": round(total_watch_ms / 60000.0, 1) if total_watch_ms else None,
                "like_rate": like_rate,
                "share_rate": share_rate,
                "save_rate": save_rate,
                "source": "live_insights" if live.get("live_insights") else ("live_basic" if live.get("live_basic") else ("snapshot" if hist else "state_only")),
                "thumbnail_url": live.get("thumbnail_url"),
                "cover_rel": cover_rel,
            })

        # Compute upcoming queue schedule + TikTok sync parity
        if adef["kind"] == "softspots":
            upcoming_raw = compute_softspots_upcoming(acct_dir, acct_cfg, posted_folders, now_pt)
        else:
            upcoming_raw = compute_reelpost_upcoming(adef, acct_dir, acct_cfg, posted_folders, now_pt)

        prev_tt = prev_accounts.get(aid, {}).get("tiktok") if aid in prev_accounts else None
        tiktok_info, upcoming = compute_tiktok_status(aid, tiktok_map, upcoming_raw, today_pt_str, prev_tt)
        all_upcoming_out.extend(upcoming)

        ready_count = len(upcoming)
        runway_days = round(ready_count / posts_per_day, 1) if enabled else 0.0
        last_slot = upcoming[-1]["scheduled_at"] if upcoming else None
        next_slot = upcoming[0]["scheduled_at"] if upcoming else None

        if not enabled:
            health = "paused"
        elif runway_days >= 4.0:
            health = "healthy"
        elif runway_days >= 2.0:
            health = "warning"
        else:
            health = "urgent"

        acct_denom = acct_reach if acct_reach > 0 else acct_views
        avg_like_rate = round((acct_likes / acct_denom) * 100.0, 2) if acct_denom > 0 else None
        avg_watch_sec = round((sum(watch_times_ms) / len(watch_times_ms)) / 1000.0, 2) if watch_times_ms else None

        accounts_out.append({
            "id": aid,
            "name": adef["name"],
            "handle": adef["handle"],
            "niche": adef["niche"],
            "accent": adef["accent"],
            "enabled": enabled,
            "api": adef["api"],
            "post_times": post_times,
            "posts_per_day": posts_per_day,
            "followers": profile.get("followers"),
            "following": profile.get("following"),
            "media_count": profile.get("media_count"),
            "profile_picture_url": profile.get("profile_picture_url"),
            "profile_error": profile.get("profile_error"),
            "posted_count": len(posted_list),
            "ready_count": ready_count,
            "runway_days": runway_days,
            "health": health,
            "next_slot": next_slot,
            "last_slot": last_slot,
            "tiktok": tiktok_info,
            "totals": {
                "views": acct_views,
                "reach": acct_reach,
                "likes": acct_likes,
                "comments": acct_comments,
                "shares": acct_shares,
                "saved": acct_saves,
                "like_rate": avg_like_rate,
                "avg_watch_sec": avg_watch_sec,
            },
            "data_quality": {
                "live_profile": bool(profile and "profile_error" not in profile),
                "live_insights_reels": insights_reels_count,
                "live_basic_reels": live_basic_count,
            },
        })

    # Sort upcoming chronologically
    all_upcoming_out.sort(key=lambda x: x["scheduled_at"])

    # Build daily snapshot & multi-day history for trend charts
    daily_dir = ROOT / "stats" / "daily"
    daily_dir.mkdir(parents=True, exist_ok=True)
    today_pt = now_pt.strftime("%Y-%m-%d")

    today_totals = {
        "date": today_pt,
        "synced_at": now_utc.isoformat(),
        "total_followers": sum((a["followers"] or 0) for a in accounts_out),
        "total_views": sum(a["totals"]["views"] for a in accounts_out),
        "total_reach": sum(a["totals"]["reach"] for a in accounts_out),
        "total_likes": sum(a["totals"]["likes"] for a in accounts_out),
        "total_shares": sum(a["totals"]["shares"] for a in accounts_out),
        "total_saved": sum(a["totals"]["saved"] for a in accounts_out),
        "total_posted": sum(a["posted_count"] for a in accounts_out),
        "by_account": {
            a["id"]: {
                "followers": a["followers"],
                "views": a["totals"]["views"],
                "likes": a["totals"]["likes"],
                "shares": a["totals"]["shares"],
                "saved": a["totals"]["saved"],
                "posted": a["posted_count"],
            }
            for a in accounts_out
        },
    }
    (daily_dir / f"{today_pt}.json").write_text(json.dumps(today_totals, indent=2) + "\n")

    # Assemble combined historical trend series (older 2026-*.json snapshots + daily/ snapshots)
    history_by_date: dict[str, dict] = {}
    for snap in sorted((ROOT / "stats").glob("2026-*.json")):
        dstr = snap.stem
        try:
            raw = json.loads(snap.read_text())
        except Exception:
            continue
        if not isinstance(raw, dict):
            continue
        tv = tr = tl = tsh = tsv = tp = 0
        valid_rows = 0
        by_acct = {}
        for aid, rows in raw.items():
            if not isinstance(rows, list):
                continue
            av = al = ash = asv = 0
            for r in rows:
                if isinstance(r, dict) and "error" not in r:
                    valid_rows += 1
                    av += int(r.get("views") or 0)
                    tr += int(r.get("reach") or 0)
                    al += int(r.get("likes") or 0)
                    ash += int(r.get("shares") or 0)
                    asv += int(r.get("saved") or 0)
                    tp += 1
            tv += av
            tl += al
            tsh += ash
            tsv += asv
            by_acct[aid] = {"views": av, "likes": al, "shares": ash, "saved": asv}
        if valid_rows > 0:
            history_by_date[dstr] = {
                "date": dstr,
                "total_followers": None,
                "total_views": tv,
                "total_reach": tr,
                "total_likes": tl,
                "total_shares": tsh,
                "total_saved": tsv,
                "total_posted": tp,
                "by_account": by_acct,
            }
    for snap in sorted(daily_dir.glob("*.json")):
        try:
            item = json.loads(snap.read_text())
            if isinstance(item, dict) and item.get("date"):
                history_by_date[item["date"]] = item
        except Exception:
            continue

    history_list = [history_by_date[k] for k in sorted(history_by_date.keys())]

    # Summary KPIs
    active_accounts = [a for a in accounts_out if a["enabled"]]
    shortest_runway = min((a["runway_days"] for a in active_accounts), default=0.0)
    total_views = sum(a["totals"]["views"] for a in accounts_out)
    total_reach = sum(a["totals"]["reach"] for a in accounts_out)
    total_likes = sum(a["totals"]["likes"] for a in accounts_out)
    total_shares = sum(a["totals"]["shares"] for a in accounts_out)
    total_saved = sum(a["totals"]["saved"] for a in accounts_out)
    total_followers = sum((a["followers"] or 0) for a in accounts_out)
    tiktok_followers = sum(((a.get("tiktok") or {}).get("followers") or 0) for a in accounts_out)
    tiktok_likes = sum(((a.get("tiktok") or {}).get("likes") or 0) for a in accounts_out)
    denom = total_reach if total_reach > 0 else total_views

    payload = {
        "generated_at": now_utc.isoformat(),
        "generated_at_pt": now_pt.strftime("%b %d, %Y · %I:%M %p PT"),
        "live_accounts_synced": live_accounts_synced,
        "summary": {
            "active_accounts": len(active_accounts),
            "total_accounts": len(accounts_out),
            "total_followers": total_followers,
            "tiktok_followers": tiktok_followers,
            "tiktok_likes": tiktok_likes,
            "total_views": total_views,
            "total_reach": total_reach,
            "total_likes": total_likes,
            "total_shares": total_shares,
            "total_saved": total_saved,
            "avg_like_rate": round((total_likes / denom) * 100.0, 2) if denom > 0 else None,
            "total_posted": sum(a["posted_count"] for a in accounts_out),
            "total_queued": len(all_upcoming_out),
            "shortest_runway_days": shortest_runway,
        },
        "accounts": accounts_out,
        "reels": all_reels_out,
        "upcoming": all_upcoming_out,
        "history": history_list,
    }
    return payload


def main() -> None:
    payload = build_dashboard_data()
    out_path = ROOT / "stats" / "dashboard-data.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2) + "\n")
    s = payload["summary"]
    print(
        f"Synced dashboard-data.json | live_profiles={payload['live_accounts_synced']}/10 "
        f"| followers={s['total_followers']} | views={s['total_views']} | likes={s['total_likes']} "
        f"| posted={s['total_posted']} | queued={s['total_queued']} | shortest_runway={s['shortest_runway_days']}d"
    )


if __name__ == "__main__":
    main()
