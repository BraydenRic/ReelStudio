"""One video account: its settings, secrets, queue of Reels and posting record.

An account is a top-level folder of the repo (endlessplace/, …) whose
account.json has a "posting" section:

    "posting": {
      "instagram_username": "the.endless.place",
      "secret_prefix": "ENDLESSPLACE_",       GitHub secrets: <prefix>IG_USER_ID, …
      "reels_folder": "reels",               one sub-folder per Reel, posted in name order
      "video": "reel-main.mp4",              the file to post from each Reel folder, or a list
                                             to rotate through: Reel 1 gets the first, Reel 2
                                             the second, and so on (by folder order)
      "caption": "…",                        default caption (a folder's caption.txt wins)
      "facebook": true,                      also post to the linked Facebook Page
      "enabled": false,                      the schedule posts only when true
      "ai_generated": true,                  TikTok's "AI-generated content" label (default
                                             true: the Flow accounts are AI video; false for
                                             accounts made without AI, e.g. 88chimes' Blender renders)
      "schedule": {"timezone": "America/Los_Angeles", "post_times": ["15:00"],
                   "min_hours_between_posts": 3}
    }

A Reel folder can override the video with a post.json ({"video": "reel-heavens.mp4"})
and the caption with caption.txt; a cover.jpg there becomes the Instagram cover
(9:16 JPEG, under 8 MB, pushed to GitHub before the post). A folder without its video file is still being
made and is skipped.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

REPO_ROOT = Path(__file__).resolve().parent.parent
# Where Instagram can fetch a Reel's media/cover (this repo is public).
PUBLIC_FILES = f"https://raw.githubusercontent.com/{os.environ.get('GITHUB_REPOSITORY', 'BraydenRic/ReelStudio')}/main/"
SECRET_KEYS = ("IG_USER_ID", "FB_PAGE_ID", "FB_PAGE_TOKEN")
IG_LOGIN_SECRET_KEYS = ("IG_USER_ID", "IG_ACCESS_TOKEN")
AUTH_MODES = ("facebook_page", "instagram_login")

# Instagram's hard limits (Meta's media reference).
MAX_CAPTION_CHARACTERS = 2200
MAX_HASHTAGS = 30


class AccountError(RuntimeError):
    """The account's settings or a Reel folder are wrong or incomplete."""


@dataclass(frozen=True)
class Reel:
    folder: Path
    video: Path
    caption: str
    # From post.json "not_before" (account time zone): the Reel and everything
    # after it waits until then, e.g. to keep one Reel a day after an off-slot post.
    not_before: datetime | None = None
    # A folder's cover.jpg, as the public GitHub URL Instagram fetches it from
    # (Instagram's cover_url must be a public link; the repo is public). The
    # file has to be pushed before the post runs.
    cover_url: str | None = None
    # Public GitHub raw URL for the Reel's video file, used by instagram_login
    # accounts (graph.instagram.com pulls Reels from a public video_url).
    video_url: str | None = None

    @property
    def name(self) -> str:
        return self.folder.name


@dataclass(frozen=True)
class Account:
    name: str
    folder: Path
    instagram_username: str
    secret_prefix: str
    reels_folder: Path
    video_names: tuple[str, ...]
    caption: str
    facebook: bool
    enabled: bool = False
    schedule: dict = field(default_factory=dict)
    # TikTok's AI-generated label must match how the videos are made: on for
    # the Flow (AI video) accounts, off for real 3D renders (88chimes).
    ai_generated: bool = True
    # "facebook_page" (graph.facebook.com + rupload + optional FB Page) or
    # "instagram_login" (graph.instagram.com using IG_ACCESS_TOKEN + video_url).
    auth: str = "facebook_page"
    # Optional explicit mapping from logical key (e.g. "IG_USER_ID") to exact
    # GitHub secret / env var name (e.g. "IG_USER_ID_CHRISTIANITY").
    secrets_map: dict[str, str] = field(default_factory=dict)

    @property
    def state_path(self) -> Path:
        return self.folder / "state.json"

    @property
    def env_path(self) -> Path:
        return self.folder / ".env"

    def secret_key_name(self, key: str) -> str:
        if key in self.secrets_map:
            return self.secrets_map[key]
        return self.secret_prefix + key

    def secret_names(self) -> list[str]:
        """The GitHub secret names the workflow must pass for this account."""
        if self.auth == "instagram_login":
            keys = IG_LOGIN_SECRET_KEYS
        else:
            keys = SECRET_KEYS if self.facebook else ("IG_USER_ID", "FB_PAGE_TOKEN")
        return [self.secret_key_name(key) for key in keys]


def load_account(name: str, root: Path = REPO_ROOT) -> Account:
    folder = root / name
    path = folder / "account.json"
    if not path.exists():
        raise AccountError(f"no account called {name!r}: {path} is missing")
    posting = json.loads(path.read_text()).get("posting")
    if not posting:
        raise AccountError(f"{path} has no \"posting\" section, so reelpost doesn't handle it")
    auth = posting.get("auth", "facebook_page")
    if auth not in AUTH_MODES:
        raise AccountError(f"{path} \"posting.auth\" must be one of {', '.join(AUTH_MODES)}")
    secrets_map = dict(posting.get("secrets") or {})
    required = ["instagram_username", "video", "caption"]
    if not secrets_map:
        required.append("secret_prefix")
    missing = [key for key in required if not posting.get(key)]
    if missing:
        raise AccountError(f"{path} \"posting\" is missing: {', '.join(missing)}")
    schedule = posting.get("schedule", {})
    default_facebook = False if auth == "instagram_login" else True
    account = Account(
        name=name,
        folder=folder,
        instagram_username=posting["instagram_username"],
        secret_prefix=posting.get("secret_prefix", ""),
        reels_folder=folder / posting.get("reels_folder", "reels"),
        # One name, or a list rotated across the Reels (e.g. alternating sounds).
        video_names=tuple(posting["video"]) if isinstance(posting["video"], list) else (posting["video"],),
        caption=posting["caption"],
        facebook=bool(posting.get("facebook", default_facebook)),
        # Off unless switched on, so a new account never starts posting by surprise.
        enabled=posting.get("enabled") is True,
        ai_generated=posting.get("ai_generated", True) is not False,
        auth=auth,
        secrets_map=secrets_map,
        schedule={"timezone": schedule.get("timezone", "America/Los_Angeles"),
                  "post_times": schedule.get("post_times", ["12:00"]),
                  "min_hours_between_posts": schedule.get("min_hours_between_posts", 3)},
    )
    check_caption(account.caption)
    return account


def discover_accounts(root: Path = REPO_ROOT) -> list[str]:
    """Every top-level folder whose account.json has a "posting" section."""
    names = []
    for path in sorted(root.glob("*/account.json")):
        try:
            if json.loads(path.read_text()).get("posting"):
                names.append(path.parent.name)
        except ValueError:
            continue
    return names


def check_caption(caption: str) -> None:
    if not caption.strip():
        raise AccountError("the caption is empty")
    if len(caption) > MAX_CAPTION_CHARACTERS:
        raise AccountError(f"the caption is {len(caption)} characters; Instagram allows {MAX_CAPTION_CHARACTERS}")
    hashtags = re.findall(r"(?<!\w)#\w+", caption)
    if len(hashtags) > MAX_HASHTAGS:
        raise AccountError(f"the caption has {len(hashtags)} hashtags; Instagram allows {MAX_HASHTAGS}")


def read_secrets(account: Account, environ: dict[str, str] | None = None) -> dict[str, str]:
    """The account's posting values: its .env file locally, GitHub secrets in Actions.

    Secrets (<prefix><KEY>) win over the .env file, so a stale local file can't
    shadow what GitHub has.
    """
    environ = os.environ if environ is None else environ
    values: dict[str, str] = {}
    if account.env_path.exists():
        for line in account.env_path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            # Tolerate pasted quotes and stray spaces, the most common paste slips.
            values[key.strip()] = value.strip().strip("'\"")
    keys = IG_LOGIN_SECRET_KEYS if account.auth == "instagram_login" else SECRET_KEYS
    for key in keys:
        env_name = account.secret_key_name(key)
        if environ.get(env_name):
            values[key] = environ[env_name]
    return values


def write_secrets(account: Account, updates: dict[str, str]) -> None:
    """Set keys in the account's .env (git-ignored), keeping every other line."""
    path = account.env_path
    lines = path.read_text().splitlines() if path.exists() else []
    remaining = dict(updates)
    for index, line in enumerate(lines):
        key = line.split("=", 1)[0].strip() if "=" in line and not line.lstrip().startswith("#") else None
        if key in remaining:
            lines[index] = f"{key}={remaining.pop(key)}"
    lines.extend(f"{key}={value}" for key, value in remaining.items())
    path.write_text("\n".join(lines) + "\n")
    path.chmod(0o600)


def _natural_key(path: Path) -> list:
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", path.name)]


def reel_folders(account: Account) -> list[Path]:
    if not account.reels_folder.is_dir():
        return []
    return sorted((path for path in account.reels_folder.iterdir()
                   if path.is_dir() and not path.name.startswith(".")), key=_natural_key)


def default_video_name(account: Account, folder: Path) -> str:
    """The video this folder posts unless its post.json says otherwise."""
    names = account.video_names
    if len(names) == 1:
        return names[0]
    folders = [path.name for path in reel_folders(account)]
    position = folders.index(folder.name) if folder.name in folders else 0
    return names[position % len(names)]


def load_reel(account: Account, folder: Path) -> Reel | None:
    """The Reel in a folder, or None while its video hasn't been built yet."""
    video_name = default_video_name(account, folder)
    settings = json.loads((folder / "post.json").read_text()) if (folder / "post.json").exists() else {}
    video = folder / settings.get("video", video_name)
    if not video.is_file():
        return None
    caption_file = folder / "caption.txt"
    caption = caption_file.read_text().strip() if caption_file.exists() else account.caption
    check_caption(caption)
    not_before = None
    if settings.get("not_before"):
        try:
            not_before = datetime.fromisoformat(settings["not_before"]).replace(
                tzinfo=ZoneInfo(account.schedule["timezone"]))
        except ValueError:
            raise AccountError(f"{folder.name}/post.json: not_before must look like 2026-12-08T15:00") from None
    cover = folder / "cover.jpg"
    cover_url = None
    if cover.is_file():
        relative = f"{account.folder.name}/{folder.relative_to(account.folder).as_posix()}/cover.jpg"
        cover_url = PUBLIC_FILES + relative
    video_relative = f"{account.folder.name}/{video.relative_to(account.folder).as_posix()}"
    video_url = PUBLIC_FILES + video_relative
    return Reel(folder=folder, video=video, caption=caption, not_before=not_before,
                cover_url=cover_url, video_url=video_url)
