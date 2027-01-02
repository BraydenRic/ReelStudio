"""Official Meta Graph API comment fetcher, ranker, and winner engagement (like + reply).

Uses ONLY official Meta endpoints (graph.facebook.com/v27.0 or graph.instagram.com/v26.0)
via reelpost.meta. Tokens are never printed or placed into error messages.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from reelpost.meta import MetaError, graph_get, graph_post, ig_login_get, ig_login_post


@dataclass(frozen=True)
class Comment:
    id: str
    username: str
    text: str
    like_count: int
    timestamp: str


def fetch_comments(media_id: str, token: str, *, auth_mode: str = "facebook", limit: int = 100) -> list[Comment]:
    """Fetch top-level comments on `media_id` with exact like counts and usernames."""
    fields = "id,text,username,like_count,timestamp"
    if auth_mode == "instagram_login":
        data = ig_login_get(f"{media_id}/comments", token, fields=fields, limit=str(limit))
    else:
        data = graph_get(f"{media_id}/comments", fields=fields, limit=str(limit), access_token=token)

    results: list[Comment] = []
    for item in data.get("data", []):
        cid = str(item.get("id") or "").strip()
        text = str(item.get("text") or "").strip()
        if not cid or not text:
            continue
        results.append(Comment(
            id=cid,
            username=str(item.get("username") or "").strip().lstrip("@"),
            text=text,
            like_count=int(item.get("like_count") or 0),
            timestamp=str(item.get("timestamp") or ""),
        ))
    return results


def rank_candidates(
    comments: Iterable[Comment],
    *,
    own_handle: str,
    used_comment_ids: set[str] | None = None,
    min_likes: int = 0,
    max_candidates: int = 15,
    max_per_user: int = 2,
) -> list[Comment]:
    """Filter out own handle & prior winners, sort by likes (latest wins ties), cap per-user spam flooding."""
    own = own_handle.strip().lstrip("@").lower()
    used = used_comment_ids or set()
    eligible = [
        c for c in comments
        if c.id not in used
        and c.username.lower() != own
        and c.like_count >= min_likes
        and c.text.strip()
    ]
    # Highest likes first; on an exact like tie, latest comment wins (stronger like velocity).
    eligible.sort(key=lambda c: (c.like_count, c.timestamp, c.id), reverse=True)
    picked: list[Comment] = []
    per_user: dict[str, int] = {}
    for c in eligible:
        ukey = c.username.lower() if c.username else f"anon:{c.id}"
        if per_user.get(ukey, 0) >= max_per_user:
            continue
        per_user[ukey] = per_user.get(ukey, 0) + 1
        picked.append(c)
        if len(picked) >= max_candidates:
            break
    return picked


def engage_winner(
    ig_user_id: str,
    comment_id: str,
    day_number: int,
    token: str,
    *,
    auth_mode: str = "facebook",
    auto_like: bool = True,
    auto_reply: bool = True,
    progress=print,
) -> dict[str, bool]:
    """Best-effort auto-like and auto-reply on the winning comment so the winner gets notified."""
    outcome = {"liked": False, "replied": False}
    reply_msg = f"You won Day {day_number}! Your video just went live 👆"

    if auto_like:
        try:
            if auth_mode == "instagram_login":
                ig_login_post(f"{ig_user_id}/likes", token, comment_id=comment_id)
            else:
                graph_post(f"{ig_user_id}/likes", comment_id=comment_id, access_token=token)
            outcome["liked"] = True
            progress(f"liked winning comment {comment_id}")
        except MetaError as exc:
            # Liking requires instagram_manage_engagement; degrade gracefully without failing publish
            progress(f"skip auto-like ({exc})")

    if auto_reply:
        try:
            if auth_mode == "instagram_login":
                ig_login_post(f"{comment_id}/replies", token, message=reply_msg)
            else:
                graph_post(f"{comment_id}/replies", message=reply_msg, access_token=token)
            outcome["replied"] = True
            progress(f"replied to winning comment {comment_id}")
        except MetaError as exc:
            progress(f"skip auto-reply ({exc})")

    return outcome
