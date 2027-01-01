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
from concurrent.futures import ThreadPoolExecutor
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

FB_REEL_CANDIDATE_METRICS = [
    "fb_reels_total_plays",
    "blue_reels_play_count",
    "fb_reels_replay_count",
    "post_video_views",
    "post_video_views_unique",
    "post_video_avg_time_watched",
    "post_video_view_time",
    "post_video_social_actions",
    "post_impressions_unique",
    "post_media_view",
    "post_total_media_view_unique",
    "total_video_views",
    "total_video_views_unique",
    "total_video_avg_time_watched",
    "total_video_view_total_time",
    "total_video_impressions",
    "total_video_impressions_unique",
]

FB_PAGE_CANDIDATE_METRICS = [
    "page_media_view",
    "page_total_media_view_unique",
    "page_video_views",
    "page_views_total",
    "page_post_engagements",
    "page_follows",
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
        "fb_page_id_env": "SAMESTREET_FB_PAGE_ID",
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
        "fb_page_id_env": "SOFTSPOTS_FB_PAGE_ID",
        "token_env": "SOFTSPOTS_FB_PAGE_TOKEN",
        "kind": "softspots",
        "youtube_handle": "@softspots3",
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
        "fb_page_id_env": "NEVERPLACES_FB_PAGE_ID",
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
        "fb_page_id_env": "ENDLESSPLACE_FB_PAGE_ID",
        "token_env": "ENDLESSPLACE_FB_PAGE_TOKEN",
        "kind": "reelpost",
    },
    {
        "id": "88chimes",
        "name": "True Limit",
        "handle": "@truelimitlab",
        "niche": "3D Human Body & Extreme Limits",
        "accent": "#F9572A",  # vermilion redline
        "api": "facebook",
        "id_env": "CHIMES88_IG_USER_ID",
        "fb_page_id_env": "CHIMES88_FB_PAGE_ID",
        "token_env": "CHIMES88_FB_PAGE_TOKEN",
        "kind": "reelpost",
        "youtube_handle": "@truelimitlab",
    },
    {
        "id": "feralfootwork",
        "name": "Pure Sim",
        "handle": "@puresim.lab",
        "niche": "Flagship 3D Physics & Scale",
        "accent": "#94A3B8",  # cool slate
        "api": "instagram",
        "id_env": "IG_USER_ID_CHRISTIANITY",
        "token_env": "IG_ACCESS_TOKEN_CHRISTIANITY",
        "kind": "reelpost",
        "youtube_handle": "@puresimlab",
    },
    {
        "id": "topcomment",
        "name": "You Prompt It",
        "handle": "@youpromptit",
        "niche": "Top-Comment AI Reels",
        "accent": "#F472B6",  # vibrant pink
        "api": "instagram",
        "id_env": "TOPCOMMENT_IG_USER_ID",
        "token_env": "TOPCOMMENT_ACCESS_TOKEN",
        "kind": "topcomment",
        "autonomous_runway": True,
    },
    {
        "id": "minajune",
        "name": "Mina June",
        "handle": "@minajunexo",
        "niche": "AI Lifestyle & Carousels",
        "accent": "#E879F9",  # orchid
        "api": "instagram",
        "id_env": "MINAJUNE_IG_USER_ID",
        "token_env": "MINAJUNE_IG_ACCESS_TOKEN",
        "kind": "external_ig",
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
    if "data" not in ins and adef["api"] == "instagram":
        # Fallback for photo/carousel posts that don't expose Reel-only watch metrics
        ins = api_get(base, f"{media_id}/insights", token, metric="views,reach,likes,comments,shares,saved,total_interactions")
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


def extract_fb_video_id(fb_url: str | None) -> str:
    if not fb_url:
        return ""
    s = str(fb_url).strip()
    m = re.search(r"/(?:reel|videos)/(\d+)", s)
    if m:
        return m.group(1)
    if s.isdigit():
        return s
    return ""


def _parse_video_insights_response(res: dict) -> dict:
    out: dict = {}
    data = res.get("data")
    if not isinstance(data, list):
        return out
    for item in data:
        if not isinstance(item, dict):
            continue
        name = item.get("name")
        vals = item.get("values") or []
        if not name or not vals:
            continue
        first = vals[-1] if isinstance(vals[-1], dict) else vals[0]
        if isinstance(first, dict) and first.get("value") is not None:
            out[name] = first["value"]
    return out


def _safe_int(val) -> int | None:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        return int(val)
    if isinstance(val, str) and val.strip().isdigit():
        return int(val.strip())
    return None


def _pick_first_int(d: dict, keys: list[str]) -> int | None:
    for k in keys:
        if k in d and d[k] is not None:
            v = _safe_int(d[k])
            if v is not None:
                return v
    return None


def fetch_fb_page_and_reels(adef: dict, page_id: str, token: str, posted_list: list[dict]) -> dict | None:
    """Fetch Facebook Page profile, Page insights, and per-Reel performance across all posted FB Reels."""
    if not page_id or not token:
        return None

    # 1. Page profile
    prof = api_get(FB_GRAPH, page_id, token, fields="id,name,username,followers_count,fan_count,link")
    if "error" in prof:
        prof = api_get(FB_GRAPH, page_id, token, fields="id,name,followers_count,fan_count")

    page_info = {
        "page_id": page_id,
        "page_name": prof.get("name"),
        "page_username": prof.get("username"),
        "page_link": prof.get("link") or f"https://www.facebook.com/{page_id}",
        "followers": _safe_int(prof.get("followers_count")),
        "fans": _safe_int(prof.get("fan_count")),
        "profile_error": prof.get("error", {}).get("message") if "error" in prof else None,
    }

    # 2. List Page video_reels (paginated up to 300) to gather basic metadata & catch any reels not in state.json
    page_reels_map: dict[str, dict] = {}
    list_error = None
    fields_with_views = "id,description,created_time,permalink_url,views,length,likes.summary(true),comments.summary(true)"
    fields_basic = "id,description,created_time,permalink_url,length,likes.summary(true),comments.summary(true)"
    use_fields = fields_with_views
    after_cursor = None
    for _ in range(3):
        params = {"fields": use_fields, "limit": 100}
        if after_cursor:
            params["after"] = after_cursor
        res = api_get(FB_GRAPH, f"{page_id}/video_reels", token, **params)
        if "error" in res and use_fields == fields_with_views:
            use_fields = fields_basic
            params["fields"] = use_fields
            res = api_get(FB_GRAPH, f"{page_id}/video_reels", token, **params)
        if "error" in res:
            list_error = res["error"].get("message", "unknown")
            break
        for row in res.get("data") or []:
            vid = str(row.get("id") or "")
            if vid:
                page_reels_map[vid] = row
        after_cursor = (res.get("paging") or {}).get("cursors", {}).get("after")
        if not after_cursor or not (res.get("paging") or {}).get("next"):
            break

    # 3. Page-level 28-day insights probe
    page_insights_28d: dict = {}
    page_insights_errors: dict[str, str] = {}
    for m in FB_PAGE_CANDIDATE_METRICS:
        r = api_get(FB_GRAPH, f"{page_id}/insights", token, metric=m, period="days_28")
        if "data" in r and isinstance(r["data"], list) and r["data"]:
            vals = r["data"][0].get("values") or []
            if vals:
                latest = vals[-1]
                page_insights_28d[m] = latest.get("value")
        elif "error" in r:
            page_insights_errors[m] = r["error"].get("message", "error")[:160]

    # 4. Build unified list of FB reels to query (state.json order + any extra discovered on Page)
    reel_entries: list[dict] = []
    seen_vids: set[str] = set()
    for p in posted_list:
        fb_url = p.get("facebook")
        vid = extract_fb_video_id(fb_url)
        if not vid:
            continue
        seen_vids.add(vid)
        reel_entries.append({
            "folder": p.get("folder", ""),
            "video_id": vid,
            "fb_url": fb_url if str(fb_url).startswith("http") else f"https://www.facebook.com/reel/{vid}/",
            "ig_permalink": p.get("permalink"),
            "posted_at": p.get("posted_at"),
        })
    for vid, row in page_reels_map.items():
        if vid not in seen_vids:
            plink = row.get("permalink_url") or f"/reel/{vid}/"
            if plink.startswith("/"):
                plink = f"https://www.facebook.com{plink}"
            reel_entries.append({
                "folder": f"fb_only_{vid}",
                "video_id": vid,
                "fb_url": plink,
                "ig_permalink": None,
                "posted_at": row.get("created_time"),
            })

    # 5. Probe video_insights on one settled sample Reel to find exact v27 supported metrics
    supported_metrics: list[str] = []
    default_bundle_works = False
    probe_errors: dict[str, str] = {}
    probe_sample_id = None
    if reel_entries:
        sample_idx = min(max(0, len(reel_entries) // 2), len(reel_entries) - 1)
        probe_sample_id = reel_entries[sample_idx]["video_id"]

        # Test default no-metric bundle first
        def_res = api_get(FB_GRAPH, f"{probe_sample_id}/video_insights", token)
        def_parsed = _parse_video_insights_response(def_res)
        if def_parsed:
            default_bundle_works = True
            for k in def_parsed.keys():
                if k not in supported_metrics:
                    supported_metrics.append(k)
        elif "error" in def_res:
            probe_errors["_default"] = def_res["error"].get("message", "error")[:180]

        def _probe_one(metric_name: str) -> tuple[str, bool, str | None]:
            res = api_get(FB_GRAPH, f"{probe_sample_id}/video_insights", token, metric=metric_name)
            parsed = _parse_video_insights_response(res)
            if metric_name in parsed or parsed:
                return (metric_name, True, None)
            if "error" in res:
                return (metric_name, False, res["error"].get("message", "error")[:180])
            return (metric_name, False, "empty_data")

        with ThreadPoolExecutor(max_workers=8) as pool:
            for m_name, ok, err in pool.map(_probe_one, FB_REEL_CANDIDATE_METRICS):
                if ok:
                    if m_name not in supported_metrics:
                        supported_metrics.append(m_name)
                elif err:
                    probe_errors[m_name] = err

    # 6. Fetch full metrics for EVERY Facebook Reel in parallel
    def _fetch_one_fb_reel(entry: dict) -> dict:
        vid = entry["video_id"]
        row = page_reels_map.get(vid) or {}
        if not row:
            r_obj = api_get(
                FB_GRAPH,
                vid,
                token,
                fields="id,views,length,created_time,permalink_url,likes.summary(true),comments.summary(true)",
            )
            if "error" in r_obj:
                r_obj = api_get(
                    FB_GRAPH,
                    vid,
                    token,
                    fields="id,length,created_time,permalink_url,likes.summary(true),comments.summary(true)",
                )
            if "error" not in r_obj:
                row = r_obj

        raw_metrics: dict = {}
        ins_err = None
        if supported_metrics:
            ins_res = api_get(FB_GRAPH, f"{vid}/video_insights", token, metric=",".join(supported_metrics))
            raw_metrics = _parse_video_insights_response(ins_res)
            if not raw_metrics and "error" in ins_res:
                ins_err = ins_res["error"].get("message", "error")[:160]
        elif default_bundle_works:
            ins_res = api_get(FB_GRAPH, f"{vid}/video_insights", token)
            raw_metrics = _parse_video_insights_response(ins_res)
            if not raw_metrics and "error" in ins_res:
                ins_err = ins_res["error"].get("message", "error")[:160]

        # Extract likes / reactions / comments / shares from both video object & social_actions insight
        obj_likes = _safe_int(((row.get("likes") or {}).get("summary") or {}).get("total_count"))
        obj_comments = _safe_int(((row.get("comments") or {}).get("summary") or {}).get("total_count"))
        obj_views = _safe_int(row.get("views"))

        social = raw_metrics.get("post_video_social_actions")
        soc_likes = None
        soc_comments = None
        soc_shares = None
        if isinstance(social, dict):
            # Facebook returns keys like LIKE, LOVE, HAHA, WOW, SAD, ANGRY, COMMENT, SHARE (or lowercase)
            norm = {str(k).upper(): _safe_int(v) or 0 for k, v in social.items()}
            react_keys = ("LIKE", "LOVE", "CARE", "HAHA", "WOW", "SAD", "ANGRY", "REACTION")
            r_sum = sum(norm.get(k, 0) for k in react_keys)
            if any(k in norm for k in react_keys):
                soc_likes = r_sum
            if "COMMENT" in norm:
                soc_comments = norm["COMMENT"]
            if "SHARE" in norm:
                soc_shares = norm["SHARE"]

        # Optional post-level shares fallback if social_actions didn't provide shares
        post_shares = None
        if soc_shares is None:
            p_res = api_get(FB_GRAPH, f"{page_id}_{vid}", token, fields="shares")
            if "error" not in p_res and isinstance(p_res.get("shares"), dict):
                post_shares = _safe_int(p_res["shares"].get("count"))

        plays = _pick_first_int(raw_metrics, [
            "fb_reels_total_plays",
            "blue_reels_play_count",
            "post_media_view",
            "total_video_views",
            "post_video_views",
        ])
        if plays is None and obj_views is not None:
            plays = obj_views

        initial_plays = _pick_first_int(raw_metrics, ["blue_reels_play_count"])
        replays = _pick_first_int(raw_metrics, ["fb_reels_replay_count"])
        reach = _pick_first_int(raw_metrics, [
            "post_total_media_view_unique",
            "post_impressions_unique",
            "total_video_views_unique",
            "post_video_views_unique",
            "total_video_impressions_unique",
        ])
        views_3s = _pick_first_int(raw_metrics, ["post_video_views", "total_video_views"])
        avg_watch_ms = _pick_first_int(raw_metrics, ["post_video_avg_time_watched", "total_video_avg_time_watched"])
        total_watch_ms = _pick_first_int(raw_metrics, ["post_video_view_time", "total_video_view_total_time"])

        likes_vals = [x for x in (obj_likes, soc_likes) if x is not None]
        comments_vals = [x for x in (obj_comments, soc_comments) if x is not None]
        shares_vals = [x for x in (soc_shares, post_shares) if x is not None]

        likes = max(likes_vals) if likes_vals else None
        comments = max(comments_vals) if comments_vals else None
        shares = max(shares_vals) if shares_vals else None

        return {
            "folder": entry["folder"],
            "video_id": vid,
            "fb_url": entry["fb_url"],
            "ig_permalink": entry["ig_permalink"],
            "posted_at": entry["posted_at"] or row.get("created_time"),
            "length_sec": row.get("length"),
            "plays": plays,
            "initial_plays": initial_plays,
            "replays": replays,
            "views_3s": views_3s,
            "reach": reach,
            "likes": likes,
            "comments": comments,
            "shares": shares,
            "avg_watch_sec": round(avg_watch_ms / 1000.0, 2) if avg_watch_ms else None,
            "total_watch_min": round(total_watch_ms / 60000.0, 1) if total_watch_ms else None,
            "raw_metrics": raw_metrics,
            "insights_error": ins_err,
        }

    with ThreadPoolExecutor(max_workers=8) as pool:
        fb_reels = list(pool.map(_fetch_one_fb_reel, reel_entries))

    total_plays = sum((r["plays"] or 0) for r in fb_reels)
    total_initial_plays = sum((r["initial_plays"] or 0) for r in fb_reels)
    total_replays = sum((r["replays"] or 0) for r in fb_reels)
    total_views_3s = sum((r["views_3s"] or 0) for r in fb_reels)
    total_reach = sum((r["reach"] or 0) for r in fb_reels)
    total_likes = sum((r["likes"] or 0) for r in fb_reels)
    total_comments = sum((r["comments"] or 0) for r in fb_reels)
    total_shares = sum((r["shares"] or 0) for r in fb_reels)
    watch_secs = [r["avg_watch_sec"] for r in fb_reels if r["avg_watch_sec"] and r["avg_watch_sec"] > 0]
    total_watch_min = round(sum((r["total_watch_min"] or 0.0) for r in fb_reels), 1)
    reels_with_plays = sum(1 for r in fb_reels if r["plays"] is not None)

    return {
        "account_id": adef["id"],
        "account_name": adef["name"],
        "handle": adef["handle"],
        "niche": adef["niche"],
        **page_info,
        "reels_count": len(fb_reels),
        "reels_with_plays": reels_with_plays,
        "page_reels_discovered": len(page_reels_map),
        "totals": {
            "plays": total_plays,
            "initial_plays": total_initial_plays,
            "replays": total_replays,
            "views_3s": total_views_3s,
            "reach": total_reach,
            "likes": total_likes,
            "comments": total_comments,
            "shares": total_shares,
            "avg_plays_per_reel": round(total_plays / len(fb_reels), 1) if fb_reels else 0.0,
            "avg_watch_sec": round(sum(watch_secs) / len(watch_secs), 2) if watch_secs else None,
            "total_watch_min": total_watch_min,
        },
        "page_insights_28d": page_insights_28d,
        "diagnostics": {
            "probe_sample_video_id": probe_sample_id,
            "default_bundle_works": default_bundle_works,
            "supported_metrics": supported_metrics,
            "probe_errors": probe_errors,
            "page_list_error": list_error,
            "page_insights_errors": page_insights_errors,
        },
        "reels": fb_reels,
    }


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


def _parse_yt_count(text: str | None) -> int | None:
    if not text:
        return None
    m = re.search(r"([0-9][0-9.,]*)\s*([KMB])?", str(text), re.IGNORECASE)
    if not m:
        return None
    num = float(m.group(1).replace(",", ""))
    suf = (m.group(2) or "").upper()
    mult = {"K": 1_000, "M": 1_000_000, "B": 1_000_000_000}.get(suf, 1)
    return int(round(num * mult))


def fetch_youtube_public_stats(handle: str) -> dict:
    if not handle:
        return {}
    clean = "@" + handle.lstrip("@").strip()
    hdrs = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
        "Cookie": "CONSENT=YES+cb.20210328-17-p0.en+FX+667; SOCS=CAESHAgBEhJnd3NfMjAyMzA4MTAtMF9SQzIaAmVuIAEaBgiA_LyaBg",
    }
    subs = vids = views = None
    try:
        html = urllib.request.urlopen(urllib.request.Request(f"https://www.youtube.com/{clean}/about", headers=hdrs), timeout=15).read().decode("utf-8", "ignore")
        m = re.search(r"var ytInitialData = (\{.*?\});</script>", html)
        if m:
            blob = m.group(1)
            subs_m = re.search(r'"subscriberCountText":\s*"([^"]+)"', blob)
            vids_m = re.search(r'"videoCountText":\s*"([^"]+)"', blob)
            views_m = re.search(r'"viewCountText":\s*"([^"]+)"', blob)
            subs = _parse_yt_count(subs_m.group(1)) if subs_m else None
            vids = _parse_yt_count(vids_m.group(1)) if vids_m else None
            views = _parse_yt_count(views_m.group(1)) if views_m else None
    except Exception:
        pass

    # Also collect live per-video views & likes across recent Shorts + Videos (catches real-time counts before /about updates!)
    vid_ids: list[str] = []
    for tab in ("shorts", "videos"):
        try:
            thtml = urllib.request.urlopen(urllib.request.Request(f"https://www.youtube.com/{clean}/{tab}", headers=hdrs), timeout=12).read().decode("utf-8", "ignore")
            for vid in re.findall(r'"(?:videoId|entityId)":"(?:shorts-shelf-item-)?([A-Za-z0-9_-]{11})"', thtml):
                if vid not in vid_ids:
                    vid_ids.append(vid)
        except Exception:
            pass

    likes_total = None
    sum_views = 0
    if vid_ids:
        innertube_ctx = {"client": {"clientName": "WEB", "clientVersion": "2.20241201.00.00", "hl": "en", "gl": "US"}}
        json_hdrs = {"Content-Type": "application/json", "User-Agent": hdrs["User-Agent"]}

        def _fetch_vid(vid: str) -> tuple[int, int]:
            v_cnt = 0
            l_cnt = 0
            # Primary: Innertube /youtubei/v1/player + /youtubei/v1/next (datacenter-safe JSON API)
            try:
                p_req = urllib.request.Request(
                    "https://www.youtube.com/youtubei/v1/player",
                    data=json.dumps({"videoId": vid, "context": innertube_ctx}).encode("utf-8"),
                    headers=json_hdrs,
                )
                p_data = json.loads(urllib.request.urlopen(p_req, timeout=12).read().decode("utf-8", "ignore"))
                vc = (p_data.get("videoDetails") or {}).get("viewCount")
                if vc and str(vc).isdigit():
                    v_cnt = int(vc)
            except Exception:
                pass
            try:
                n_req = urllib.request.Request(
                    "https://www.youtube.com/youtubei/v1/next",
                    data=json.dumps({"videoId": vid, "context": innertube_ctx}).encode("utf-8"),
                    headers=json_hdrs,
                )
                n_raw = urllib.request.urlopen(n_req, timeout=12).read().decode("utf-8", "ignore")
                lm = re.search(r'like this video along with ([0-9,]+) other', n_raw, re.IGNORECASE)
                if not lm:
                    lm = re.search(r'"factoidRenderer":\{"value":\{"simpleText":"([0-9.,KMB]+)"\},"label":\{"simpleText":"Likes"\}', n_raw)
                if lm:
                    l_cnt = _parse_yt_count(lm.group(1)) or 0
                if v_cnt == 0:
                    vm = re.search(r'"factoidRenderer":\{"value":\{"simpleText":"([0-9.,KMB]+)"\},"label":\{"simpleText":"Views"\}', n_raw)
                    if vm:
                        v_cnt = _parse_yt_count(vm.group(1)) or 0
            except Exception:
                pass
            # Fallback: watch page HTML with consent cookie
            if v_cnt == 0 and l_cnt == 0:
                try:
                    vh = urllib.request.urlopen(urllib.request.Request(f"https://www.youtube.com/watch?v={vid}", headers=hdrs), timeout=12).read().decode("utf-8", "ignore")
                    vm = re.search(r'"viewCount":"(\d+)"', vh)
                    lm = re.search(r'like this video along with ([0-9,]+) other', vh, re.IGNORECASE)
                    v_cnt = int(vm.group(1)) if vm else 0
                    l_cnt = int(lm.group(1).replace(",", "")) if lm else 0
                except Exception:
                    pass
            return v_cnt, l_cnt

        with ThreadPoolExecutor(max_workers=6) as pool:
            pairs = list(pool.map(_fetch_vid, vid_ids[:30]))
        sum_views = sum(p[0] for p in pairs)
        likes_total = sum(p[1] for p in pairs)
        if vids is None:
            vids = len(vid_ids)

    if sum_views > (views or 0):
        views = sum_views

    if subs is None and vids is None and views is None and likes_total is None:
        return {}
    return {
        "subscribers": subs,
        "videos": vids,
        "views": views,
        "likes": likes_total,
    }


def load_external_queues() -> dict:
    p = ROOT / "stats" / "external-queues.json"
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text())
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
    external_queues = load_external_queues()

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
    fb_accounts_out = []
    live_accounts_synced = 0
    live_fb_pages_synced = 0

    for adef in ACCOUNT_DEFS:
        aid = adef["id"]
        acct_dir = ROOT / aid
        ext_q = external_queues.get(aid) or {}
        if adef["kind"] == "topcomment":
            acct_cfg = json.loads((acct_dir / "config.json").read_text()) if (acct_dir / "config.json").exists() else {}
            posting_cfg = {}
            enabled = bool(acct_cfg.get("enabled", True))
            post_hour = int(acct_cfg.get("post_hour_local", 12))
            post_times = [f"{post_hour:02d}:00"]
            posts_per_day = 1
            state_path = acct_dir / "state.json"
            raw_hist = json.loads(state_path.read_text()).get("history", []) if state_path.exists() else []
            posted_list = [
                {
                    "folder": f"day_{int(h.get('day', i + 1)):02d}",
                    "media_id": h.get("media_id", ""),
                    "permalink": h.get("permalink"),
                    "posted_at": h.get("posted_at"),
                    "caption": (f"Day {h.get('day')}: {h.get('winner_quote')}" if h.get("winner_quote") else f"Day {h.get('day')} — Top comment chooses tomorrow's AI reel"),
                }
                for i, h in enumerate(raw_hist)
            ]
        elif adef["kind"] == "external_ig":
            acct_cfg = {}
            posting_cfg = {}
            enabled = bool(ext_q.get("enabled", True))
            post_times = ext_q.get("post_times", ["11:00"])
            posts_per_day = max(1, int(ext_q.get("posts_per_day", len(post_times))))
            posted_list = []
        else:
            acct_cfg = json.loads((acct_dir / "account.json").read_text()) if (acct_dir / "account.json").exists() else {}
            posting_cfg = acct_cfg.get("posting", {})
            enabled = bool(posting_cfg.get("enabled", True))
            sched_cfg = posting_cfg.get("schedule") or acct_cfg.get("schedule") or {}
            post_times = sched_cfg.get("post_times", ["12:00"])
            posts_per_day = max(1, len(post_times))
            state_path = acct_dir / "state.json"
            posted_list = json.loads(state_path.read_text()).get("posted", []) if state_path.exists() else []

        ig_id = os.environ.get(adef["id_env"], "").strip()
        token = os.environ.get(adef["token_env"], "").strip()
        fb_page_id = os.environ.get(adef.get("fb_page_id_env", ""), "").strip() if adef.get("fb_page_id_env") else ""

        if adef["kind"] == "external_ig" and token:
            mlist = api_get(
                IG_GRAPH,
                "me/media",
                token,
                fields="id,caption,media_type,permalink,timestamp,like_count,comments_count,thumbnail_url",
                limit=35,
            )
            for idx_m, m_item in enumerate(reversed(mlist.get("data") or [])):
                posted_list.append({
                    "folder": f"ig_{idx_m + 1:02d}",
                    "media_id": str(m_item.get("id", "")),
                    "permalink": m_item.get("permalink"),
                    "posted_at": m_item.get("timestamp"),
                    "caption": (m_item.get("caption") or "").strip(),
                    "media_type": m_item.get("media_type"),
                })

        posted_folders = {p.get("folder", "") for p in posted_list}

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

        # Fetch Facebook Page + all Facebook Reels stats if this account posts to a Facebook Page
        fb_data = fetch_fb_page_and_reels(adef, fb_page_id, token, posted_list) if (fb_page_id and token) else None
        fb_reel_by_folder: dict[str, dict] = {}
        if fb_data is not None:
            live_fb_pages_synced += 1
            fb_accounts_out.append(fb_data)
            for fr in fb_data["reels"]:
                fb_reel_by_folder[fr["folder"]] = fr
        elif aid in prev_accounts and prev_accounts[aid].get("facebook"):
            # Offline preservation of previous FB summary
            pass

        # Fetch per-Reel IG stats in parallel (most recent 35 per account to stay fast and under API limits)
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

        recent_cutoff = max(0, len(posted_list) - 35)
        live_by_idx: dict[int, dict] = {}
        if token and posted_list:
            to_fetch = [
                (idx, p.get("media_id", ""))
                for idx, p in enumerate(posted_list)
                if idx >= recent_cutoff and p.get("media_id")
            ]
            with ThreadPoolExecutor(max_workers=6) as pool:
                for idx, res in zip(
                    (i for i, _ in to_fetch),
                    pool.map(lambda pair: fetch_media_metrics(adef, pair[1], token), to_fetch),
                ):
                    live_by_idx[idx] = res

        for idx, p in enumerate(posted_list):
            folder_name = p.get("folder", "")
            media_id = p.get("media_id", "")
            folder_path = acct_dir / reels_dir_name / folder_name

            live = live_by_idx.get(idx, {})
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

            fb_r = fb_reel_by_folder.get(folder_name)
            prev_fb_r = prev_r.get("facebook") if isinstance(prev_r, dict) else None
            fb_reel_summary = None
            if fb_r is not None:
                fb_reel_summary = {
                    "video_id": fb_r["video_id"],
                    "url": fb_r["fb_url"],
                    "plays": fb_r["plays"],
                    "reach": fb_r["reach"],
                    "likes": fb_r["likes"],
                    "comments": fb_r["comments"],
                    "shares": fb_r["shares"],
                    "avg_watch_sec": fb_r["avg_watch_sec"],
                }
            elif prev_fb_r:
                fb_reel_summary = prev_fb_r
            elif p.get("facebook"):
                fb_reel_summary = {"url": p.get("facebook")}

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
                "caption": p.get("caption") or read_caption(folder_path, posting_cfg.get("caption", "")),
                "format": p.get("media_type") or infer_format(aid, folder_path, folder_name),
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
                "facebook": fb_reel_summary,
            })

        # Compute upcoming queue schedule + TikTok sync parity + YouTube stats
        autonomous_runway = bool(adef.get("autonomous_runway", False))
        if adef["kind"] == "softspots":
            upcoming_raw = compute_softspots_upcoming(acct_dir, acct_cfg, posted_folders, now_pt)
        elif adef["kind"] in ("topcomment", "external_ig"):
            upcoming_raw = []
        else:
            upcoming_raw = compute_reelpost_upcoming(adef, acct_dir, acct_cfg, posted_folders, now_pt)

        prev_tt = prev_accounts.get(aid, {}).get("tiktok") if aid in prev_accounts else None
        tiktok_info, upcoming = compute_tiktok_status(aid, tiktok_map, upcoming_raw, today_pt_str, prev_tt)
        all_upcoming_out.extend(upcoming)

        yt_handle = adef.get("youtube_handle")
        prev_yt = prev_accounts.get(aid, {}).get("youtube") if aid in prev_accounts else None
        if yt_handle:
            live_yt = fetch_youtube_public_stats(yt_handle)
            yt_subs = live_yt.get("subscribers", (prev_yt or {}).get("subscribers"))
            yt_vids = live_yt.get("videos", (prev_yt or {}).get("videos"))
            yt_views = live_yt.get("views", (prev_yt or {}).get("views"))
            yt_likes = live_yt.get("likes", (prev_yt or {}).get("likes"))
            youtube_info = {
                "enabled": True,
                "handle": yt_handle,
                "url": f"https://www.youtube.com/{yt_handle}",
                "subscribers": yt_subs,
                "videos": yt_vids,
                "views": yt_views,
                "likes": yt_likes,
            }
        else:
            youtube_info = {"enabled": False, "handle": None, "url": None, "subscribers": None, "videos": None, "views": None, "likes": None}

        if adef["kind"] == "external_ig":
            ready_count = int(ext_q.get("ready_count", 0))
            runway_days = round(ready_count / posts_per_day, 1) if enabled else 0.0
            last_slot = (now_pt + timedelta(days=int(runway_days))).isoformat() if ready_count > 0 else None
            next_slot = (now_pt + timedelta(days=1)).isoformat() if ready_count > 0 else None
        elif autonomous_runway:
            ready_count = 0
            runway_days = 99.0
            last_slot = None
            next_slot = (now_pt + timedelta(days=1)).replace(hour=12, minute=0, second=0, microsecond=0).isoformat()
        else:
            ready_count = len(upcoming)
            runway_days = round(ready_count / posts_per_day, 1) if enabled else 0.0
            last_slot = upcoming[-1]["scheduled_at"] if upcoming else None
            next_slot = upcoming[0]["scheduled_at"] if upcoming else None

        if not enabled:
            health = "paused"
        elif autonomous_runway or runway_days >= 4.0:
            health = "healthy"
        elif runway_days >= 2.0:
            health = "warning"
        else:
            health = "urgent"

        acct_denom = acct_reach if acct_reach > 0 else acct_views
        avg_like_rate = round((acct_likes / acct_denom) * 100.0, 2) if acct_denom > 0 else None
        avg_watch_sec = round((sum(watch_times_ms) / len(watch_times_ms)) / 1000.0, 2) if watch_times_ms else None

        fb_account_summary = None
        if fb_data is not None:
            fb_account_summary = {
                "enabled": True,
                "page_id": fb_data["page_id"],
                "page_name": fb_data["page_name"],
                "page_link": fb_data["page_link"],
                "followers": fb_data["followers"],
                "fans": fb_data["fans"],
                "reels_count": fb_data["reels_count"],
                "reels_with_plays": fb_data["reels_with_plays"],
                "totals": fb_data["totals"],
                "page_insights_28d": fb_data["page_insights_28d"],
            }
        elif aid in prev_accounts and prev_accounts[aid].get("facebook"):
            fb_account_summary = prev_accounts[aid]["facebook"]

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
            "autonomous_runway": autonomous_runway,
            "health": health,
            "next_slot": next_slot,
            "last_slot": last_slot,
            "tiktok": tiktok_info,
            "youtube": youtube_info,
            "facebook": fb_account_summary,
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
    non_auto_active = [a for a in active_accounts if not a.get("autonomous_runway")]
    shortest_runway = min((a["runway_days"] for a in non_auto_active), default=0.0)
    total_views = sum(a["totals"]["views"] for a in accounts_out)
    total_reach = sum(a["totals"]["reach"] for a in accounts_out)
    total_likes = sum(a["totals"]["likes"] for a in accounts_out)
    total_shares = sum(a["totals"]["shares"] for a in accounts_out)
    total_saved = sum(a["totals"]["saved"] for a in accounts_out)
    total_followers = sum((a["followers"] or 0) for a in accounts_out)
    tiktok_followers = sum(((a.get("tiktok") or {}).get("followers") or 0) for a in accounts_out)
    tiktok_likes = sum(((a.get("tiktok") or {}).get("likes") or 0) for a in accounts_out)
    youtube_subscribers = sum(((a.get("youtube") or {}).get("subscribers") or 0) for a in accounts_out)
    youtube_views = sum(((a.get("youtube") or {}).get("views") or 0) for a in accounts_out)
    youtube_likes = sum(((a.get("youtube") or {}).get("likes") or 0) for a in accounts_out)
    youtube_videos = sum(((a.get("youtube") or {}).get("videos") or 0) for a in accounts_out)
    fb_followers = sum(((a.get("facebook") or {}).get("followers") or 0) for a in accounts_out)
    fb_plays = sum((((a.get("facebook") or {}).get("totals") or {}).get("plays") or 0) for a in accounts_out)
    fb_likes = sum((((a.get("facebook") or {}).get("totals") or {}).get("likes") or 0) for a in accounts_out)
    fb_comments = sum((((a.get("facebook") or {}).get("totals") or {}).get("comments") or 0) for a in accounts_out)
    fb_shares = sum((((a.get("facebook") or {}).get("totals") or {}).get("shares") or 0) for a in accounts_out)
    fb_reels_count = sum(((a.get("facebook") or {}).get("reels_count") or 0) for a in accounts_out)
    denom = total_reach if total_reach > 0 else total_views

    payload = {
        "generated_at": now_utc.isoformat(),
        "generated_at_pt": now_pt.strftime("%b %d, %Y · %I:%M %p PT"),
        "live_accounts_synced": live_accounts_synced,
        "live_fb_pages_synced": live_fb_pages_synced,
        "summary": {
            "active_accounts": len(active_accounts),
            "total_accounts": len(accounts_out),
            "total_followers": total_followers,
            "tiktok_followers": tiktok_followers,
            "tiktok_likes": tiktok_likes,
            "youtube_subscribers": youtube_subscribers,
            "youtube_views": youtube_views,
            "youtube_likes": youtube_likes,
            "youtube_videos": youtube_videos,
            "facebook_followers": fb_followers,
            "facebook_plays": fb_plays,
            "facebook_likes": fb_likes,
            "facebook_comments": fb_comments,
            "facebook_shares": fb_shares,
            "facebook_reels_count": fb_reels_count,
            "total_views": total_views,
            "total_reach": total_reach,
            "total_likes": total_likes,
            "total_shares": total_shares,
            "total_saved": total_saved,
            "avg_like_rate": round((total_likes / denom) * 100.0, 2) if denom > 0 else None,
            "total_posted": sum(a["posted_count"] for a in accounts_out),
            "total_queued": sum(a["ready_count"] for a in accounts_out),
            "shortest_runway_days": shortest_runway,
        },
        "accounts": accounts_out,
        "reels": all_reels_out,
        "upcoming": all_upcoming_out,
        "history": history_list,
    }

    fb_payload = None
    if fb_accounts_out:
        fb_payload = {
            "generated_at": now_utc.isoformat(),
            "generated_at_pt": now_pt.strftime("%b %d, %Y · %I:%M %p PT"),
            "pages_synced": live_fb_pages_synced,
            "summary": {
                "followers": fb_followers,
                "reels_count": fb_reels_count,
                "plays": fb_plays,
                "reach": sum((((a.get("facebook") or {}).get("totals") or {}).get("reach") or 0) for a in accounts_out),
                "likes": fb_likes,
                "comments": fb_comments,
                "shares": fb_shares,
            },
            "pages": fb_accounts_out,
        }
    return payload, fb_payload


def main() -> None:
    payload, fb_payload = build_dashboard_data()
    out_path = ROOT / "stats" / "dashboard-data.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2) + "\n")
    if fb_payload is not None:
        fb_path = ROOT / "stats" / "facebook-reels.json"
        fb_path.write_text(json.dumps(fb_payload, indent=2) + "\n")
    s = payload["summary"]
    print(
        f"Synced dashboard-data.json | live_profiles={payload['live_accounts_synced']}/{len(payload['accounts'])} "
        f"| yt_subs={s['youtube_subscribers']} | yt_views={s['youtube_views']} "
        f"| fb_pages={payload['live_fb_pages_synced']}/5 | ig_followers={s['total_followers']} | ig_views={s['total_views']} "
        f"| posted={s['total_posted']} | queued={s['total_queued']} | shortest_runway={s['shortest_runway_days']}d"
    )


if __name__ == "__main__":
    main()
