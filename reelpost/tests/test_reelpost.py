import json
import re
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from reelpost import cli, meta
from reelpost.account import (REPO_ROOT, AccountError, discover_accounts, load_account, load_reel, read_secrets,
                              reel_folders)
from reelpost.schedule import is_due, load_state, record_extra, record_post

PACIFIC = ZoneInfo("America/Los_Angeles")


def make_account(root: Path, **posting) -> Path:
    folder = root / "dreamy"
    (folder / "reels").mkdir(parents=True)
    settings = {"instagram_username": "dreamy.test", "secret_prefix": "DREAMY_", "video": "reel.mp4",
                "caption": "default caption #dreamy", "enabled": True,
                "schedule": {"timezone": "America/Los_Angeles", "post_times": ["15:00"]}}
    settings.update(posting)
    (folder / "account.json").write_text(json.dumps({"posting": settings}))
    return folder


def add_reel(folder: Path, name: str, video: str = "reel.mp4") -> Path:
    reel = folder / "reels" / name
    reel.mkdir(parents=True, exist_ok=True)
    (reel / video).write_bytes(b"fake mp4")
    return reel


# ---- accounts and Reels --------------------------------------------------------

def test_only_folders_with_a_posting_section_are_accounts(tmp_path):
    make_account(tmp_path)
    (tmp_path / "softspots").mkdir()
    (tmp_path / "softspots" / "account.json").write_text(json.dumps({"schedule": {}}))
    assert discover_accounts(tmp_path) == ["dreamy"]


def test_accounts_are_off_unless_enabled_is_true(tmp_path):
    make_account(tmp_path, enabled="yes")
    assert load_account("dreamy", tmp_path).enabled is False


@pytest.mark.parametrize("ai_generated", [True, False])
def test_tiktok_ai_label_follows_the_account(tmp_path, ai_generated):
    from reelpost import tiktok_studio
    folder = make_account(tmp_path, ai_generated=ai_generated)
    add_reel(folder, "01")
    batch = tiktok_studio.commands(load_account("dreamy", tmp_path), "01", None)
    clicks_the_label = any(line.startswith("click") and "aigc" in line for line in batch.splitlines())
    assert clicks_the_label is ai_generated
    assert ("AI label off (not AI-made)" in batch) is not ai_generated


def test_missing_settings_are_named(tmp_path):
    make_account(tmp_path, caption="")
    with pytest.raises(AccountError, match="caption"):
        load_account("dreamy", tmp_path)


def test_reels_go_in_name_order_and_unbuilt_folders_wait(tmp_path):
    folder = make_account(tmp_path)
    add_reel(folder, "10")
    add_reel(folder, "02")
    (folder / "reels" / "03").mkdir()          # still being made: no video yet
    account = load_account("dreamy", tmp_path)
    assert [path.name for path in reel_folders(account)] == ["02", "03", "10"]
    assert load_reel(account, folder / "reels" / "03") is None


def test_a_folder_can_pick_its_video_and_caption(tmp_path):
    folder = make_account(tmp_path)
    reel = add_reel(folder, "01", video="reel-heavens.mp4")
    (reel / "post.json").write_text(json.dumps({"video": "reel-heavens.mp4"}))
    (reel / "caption.txt").write_text("its own caption\n")
    loaded = load_reel(load_account("dreamy", tmp_path), reel)
    assert loaded.video.name == "reel-heavens.mp4"
    assert loaded.caption == "its own caption"


def test_too_many_hashtags_are_refused(tmp_path):
    folder = make_account(tmp_path)
    reel = add_reel(folder, "01")
    (reel / "caption.txt").write_text(" ".join(f"#t{n}" for n in range(31)))
    with pytest.raises(AccountError, match="hashtags"):
        load_reel(load_account("dreamy", tmp_path), reel)


def test_github_secrets_win_over_the_env_file(tmp_path):
    folder = make_account(tmp_path)
    (folder / ".env").write_text("IG_USER_ID='local'\nFB_PAGE_TOKEN=local-token\n")
    values = read_secrets(load_account("dreamy", tmp_path), environ={"DREAMY_IG_USER_ID": "from-github"})
    assert values["IG_USER_ID"] == "from-github"
    assert values["FB_PAGE_TOKEN"] == "local-token"


# ---- schedule ------------------------------------------------------------------

SCHEDULE = {"timezone": "America/Los_Angeles", "post_times": ["15:00"], "min_hours_between_posts": 3}


def at(day: int, hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 12, day, hour, minute, tzinfo=PACIFIC)


def posted(*moments: datetime) -> dict:
    return {"posted": [{"folder": str(n), "posted_at": moment.isoformat()} for n, moment in enumerate(moments)]}


def test_first_post_waits_for_the_slot():
    assert is_due(posted(), SCHEDULE, now=at(8, 14, 59))[0] is False
    assert is_due(posted(), SCHEDULE, now=at(8, 15, 0))[0] is True


def test_one_post_per_day():
    assert is_due(posted(at(8, 15, 20)), SCHEDULE, now=at(8, 23))[0] is False
    assert is_due(posted(at(8, 15, 20)), SCHEDULE, now=at(9, 15, 5))[0] is True


def test_a_late_run_still_posts_that_slot():
    # GitHub often runs the schedule hours late; the day's slot still posts.
    assert is_due(posted(at(7, 15)), SCHEDULE, now=at(8, 22))[0] is True


# ---- posting (Meta is faked) ---------------------------------------------------

@pytest.fixture
def fake_meta(monkeypatch):
    calls = []

    def graph_post(path, **params):
        calls.append(("post", path, params))
        if path.endswith("/media"):
            return {"id": "container1"}
        if path.endswith("/media_publish"):
            return {"id": "media1"}
        if path.endswith("/video_reels") and params.get("upload_phase") == "start":
            return {"video_id": "fbvideo1"}
        return {"success": True}

    def graph_get(path, **params):
        calls.append(("get", path, params))
        if params.get("fields") == "status_code,status":
            return {"status_code": "FINISHED"}
        if params.get("fields") == "permalink":
            return {"permalink": "https://www.instagram.com/reel/abc/"}
        if params.get("fields") == "status":
            return {"status": {"publishing_phase": {"status": "complete"}}}
        if params.get("fields") == "permalink_url":
            return {"permalink_url": "/reel/123/"}
        return {}

    def send(request, label, timeout=None):
        calls.append(("send", label, dict(request.header_items())))
        return {"success": True}

    monkeypatch.setattr(meta, "graph_post", graph_post)
    monkeypatch.setattr(meta, "graph_get", graph_get)
    monkeypatch.setattr(meta, "send", send)
    return calls


@pytest.fixture
def account_on_disk(tmp_path, monkeypatch):
    folder = make_account(tmp_path)
    add_reel(folder, "01")
    (folder / ".env").write_text("IG_USER_ID=ig1\nFB_PAGE_ID=page1\nFB_PAGE_TOKEN=secret-token\n")
    real_load = load_account
    monkeypatch.setattr(cli, "load_account", lambda name: real_load(name, tmp_path))
    return folder


def test_next_posts_to_instagram_then_facebook_and_records_both(fake_meta, account_on_disk, capsys):
    assert cli.main(["dreamy", "next"]) == 0
    state = load_state(account_on_disk / "state.json")
    assert state["posted"][0]["folder"] == "01"
    assert state["posted"][0]["permalink"] == "https://www.instagram.com/reel/abc/"
    assert state["posted"][0]["facebook"] == "https://www.facebook.com/reel/123/"
    # The token travels in a header or a POST body, never printed.
    assert "secret-token" not in capsys.readouterr().out
    uploads = [call for call in fake_meta if call[0] == "send"]
    assert all(call[2]["Authorization"] == "OAuth secret-token" for call in uploads)


def test_check_mode_publishes_nothing_and_records_nothing(fake_meta, account_on_disk):
    assert cli.main(["dreamy", "next", "--check"]) == 0
    assert not any(call[1].endswith("/media_publish") for call in fake_meta)
    assert not (account_on_disk / "state.json").exists()


def test_a_folder_is_never_posted_twice(fake_meta, account_on_disk, capsys):
    record_post(account_on_disk / "state.json", "01", "media0", None)
    assert cli.main(["dreamy", "post", str(account_on_disk / "reels" / "01")]) == 1
    assert "already posted" in capsys.readouterr().err
    assert cli.main(["dreamy", "next"]) == 0
    assert "nothing ready" in capsys.readouterr().out


def test_facebook_failure_fails_the_run_but_instagram_stays_recorded(fake_meta, account_on_disk, monkeypatch):
    def broken(*args, **kwargs):
        raise meta.MetaError("Facebook is down")
    monkeypatch.setattr(cli, "post_facebook_reel", broken)
    assert cli.main(["dreamy", "next"]) == 1
    assert load_state(account_on_disk / "state.json")["posted"][0]["media_id"] == "media1"


def test_daily_run_does_nothing_while_the_account_is_off(fake_meta, account_on_disk, capsys):
    settings = json.loads((account_on_disk / "account.json").read_text())
    settings["posting"]["enabled"] = False
    (account_on_disk / "account.json").write_text(json.dumps(settings))
    assert cli.main(["dreamy", "next", "--daily"]) == 0
    assert "is off" in capsys.readouterr().out
    assert fake_meta == []


def test_extra_details_attach_to_the_latest_record(tmp_path):
    path = tmp_path / "state.json"
    record_post(path, "01", "m1", None, now=datetime(2026, 12, 7, tzinfo=timezone.utc))
    record_extra(path, "01", "facebook", "https://fb/1")
    assert load_state(path)["posted"][0]["facebook"] == "https://fb/1"


# ---- the workflow ----------------------------------------------------------------

def test_workflow_passes_every_accounts_secrets_by_name():
    workflow = (REPO_ROOT / ".github" / "workflows" / "reels.yml").read_text()
    for name in discover_accounts():
        for secret in load_account(name).secret_names():
            assert re.search(rf"{secret}: \$\{{\{{ secrets\.{secret} \}}\}}", workflow), \
                f"add `{secret}: ${{{{ secrets.{secret} }}}}` to reels.yml for {name}"


# ---- TikTok Studio batches -------------------------------------------------------

def test_tiktok_schedule_batch_guards_before_scheduling(tmp_path):
    from reelpost import tiktok_studio
    folder = make_account(tmp_path)
    add_reel(folder, "02")
    batch = tiktok_studio.commands(load_account("dreamy", tmp_path), "02", datetime(2026, 12, 8, 15))
    lines = batch.splitlines()
    guard = next(i for i, line in enumerate(lines) if "checks not clear" in line)
    schedule = next(i for i, line in enumerate(lines) if "name: 'Schedule', exact: true" in line)
    assert guard < schedule
    assert "Tuesday, December 8th, 2026" in batch
    assert "Post', exact" not in batch          # scheduling never clicks Post
    assert 'type "default caption #dreamy "' in batch


def test_tiktok_post_now_batch_clicks_post_only_after_the_guard(tmp_path):
    from reelpost import tiktok_studio
    folder = make_account(tmp_path)
    add_reel(folder, "01")
    lines = tiktok_studio.commands(load_account("dreamy", tmp_path), "01", None).splitlines()
    guard = next(i for i, line in enumerate(lines) if "checks not clear" in line)
    post = next(i for i, line in enumerate(lines) if "name: 'Post', exact: true" in line)
    assert guard < post


def test_a_list_of_videos_rotates_across_the_reels(tmp_path):
    folder = make_account(tmp_path, video=["reel-main.mp4", "reel-heavens.mp4"])
    for name, video in (("01", "reel-main.mp4"), ("02", "reel-heavens.mp4"), ("03", "reel-main.mp4")):
        add_reel(folder, name, video=video)
    account = load_account("dreamy", tmp_path)
    picked = [load_reel(account, path).video.name for path in reel_folders(account)]
    assert picked == ["reel-main.mp4", "reel-heavens.mp4", "reel-main.mp4"]


def test_a_held_reel_waits_and_later_reels_dont_jump_ahead(tmp_path):
    folder = make_account(tmp_path)
    held = add_reel(folder, "02")
    add_reel(folder, "03")
    (held / "post.json").write_text(json.dumps({"not_before": "2026-12-08T15:00"}))
    account = load_account("dreamy", tmp_path)
    reel, skipped = cli._next_reel(account, now=at(8, 14, 59))
    assert reel is None and "held until" in skipped[-1]
    reel, _ = cli._next_reel(account, now=at(8, 15, 0))
    assert reel.name == "02"


def test_a_cover_jpg_becomes_the_instagram_cover_url(fake_meta, account_on_disk):
    (account_on_disk / "reels" / "01" / "cover.jpg").write_bytes(b"jpeg")
    assert cli.main(["dreamy", "next", "--check"]) == 0
    create = next(call for call in fake_meta if call[0] == "post" and call[1].endswith("/media"))
    assert create[2]["cover_url"] == (
        "https://raw.githubusercontent.com/BraydenRic/ReelStudio/main/dreamy/reels/01/cover.jpg")
    assert "thumb_offset" not in create[2]


def test_without_a_cover_the_first_frame_is_used(fake_meta, account_on_disk):
    assert cli.main(["dreamy", "next", "--check"]) == 0
    create = next(call for call in fake_meta if call[0] == "post" and call[1].endswith("/media"))
    assert create[2]["thumb_offset"] == "0" and "cover_url" not in create[2]


# ---- waiting for the post time ---------------------------------------------------

from reelpost.schedule import next_slot


def test_next_slot_is_today_then_tomorrow():
    noon = {"timezone": "America/Los_Angeles", "post_times": ["12:00"], "min_hours_between_posts": 3}
    assert next_slot(noon, at(9, 10, 38)) == at(9, 12)
    assert next_slot(noon, at(9, 12, 0)) == at(10, 12)
    assert next_slot(noon, at(9, 17)) == at(10, 12)


def test_facebook_wait_rides_out_the_early_not_found(monkeypatch, tmp_path):
    # 2026-12-13: right after the finish step Facebook answered "does not exist"
    # (code 100) for a Reel that was already publishing; that failed a run.
    video = tmp_path / "reel.mp4"
    video.write_bytes(b"x")
    monkeypatch.setattr(meta, "_upload_file", lambda *a, **k: None)
    monkeypatch.setattr(meta, "graph_post", lambda path, **p: {"video_id": "77"} if p.get("upload_phase") == "start"
                        else {"success": True})
    answers = iter([meta.MetaError("GET 77 failed: Object with ID '77' does not exist (code 100)"),
                    {"status": {"publishing_phase": {"status": "complete"}}},
                    {"permalink_url": "/reel/77/"}])

    def graph_get(path, **params):
        answer = next(answers)
        if isinstance(answer, Exception):
            raise answer
        return answer
    monkeypatch.setattr(meta, "graph_get", graph_get)
    link = meta.post_facebook_reel("page", "token", video, "caption", progress=lambda m: None, sleep=lambda s: None)
    assert link == "https://www.facebook.com/reel/77/"


def test_facebook_wait_still_fails_on_other_errors(monkeypatch, tmp_path):
    video = tmp_path / "reel.mp4"
    video.write_bytes(b"x")
    monkeypatch.setattr(meta, "_upload_file", lambda *a, **k: None)
    monkeypatch.setattr(meta, "graph_post", lambda path, **p: {"video_id": "77"} if p.get("upload_phase") == "start"
                        else {"success": True})

    def graph_get(path, **params):
        raise meta.MetaError("GET 77 failed: Invalid OAuth access token (code 190)")
    monkeypatch.setattr(meta, "graph_get", graph_get)
    with pytest.raises(meta.MetaError, match="code 190"):
        meta.post_facebook_reel("page", "token", video, "caption", progress=lambda m: None, sleep=lambda s: None)


def _instagram(monkeypatch, tmp_path, *, rejections, status="IN_PROGRESS"):
    """Post a Reel while the upload server rejects the first uploads; returns (result or error, calls)."""
    video = tmp_path / "reel.mp4"
    video.write_bytes(b"x")
    calls = {"containers": 0, "published": []}

    def graph_post(path, **params):
        if path.endswith("media_publish"):
            calls["published"].append(params["creation_id"])
            return {"id": "media"}
        calls["containers"] += 1
        return {"id": f"c{calls['containers']}"}

    def upload(url, *args):
        if calls["containers"] <= rejections:
            raise meta.UploadRejected("Instagram upload failed: ProcessingFailedError: Request processing failed")

    def graph_get(path, **params):
        if "permalink" in params["fields"]:
            return {"permalink": "link"}
        return {"status_code": status if int(path[1:]) <= rejections else "FINISHED"}
    monkeypatch.setattr(meta, "graph_post", graph_post)
    monkeypatch.setattr(meta, "_upload_file", upload)
    monkeypatch.setattr(meta, "graph_get", graph_get)
    return lambda: meta.post_instagram_reel("ig", "token", video, "caption", progress=lambda m: None,
                                            sleep=lambda s: None), calls


def test_instagram_retries_a_rejected_upload_and_publishes_once(monkeypatch, tmp_path):
    # 2026-12-14: random ProcessingFailedError answers cost 88chimes its noon post.
    post, calls = _instagram(monkeypatch, tmp_path, rejections=3)
    assert post().permalink == "link"
    assert calls == {"containers": 4, "published": ["c4"]}


def test_instagram_uses_a_rejected_container_that_finished_anyway(monkeypatch, tmp_path):
    post, calls = _instagram(monkeypatch, tmp_path, rejections=1, status="FINISHED")
    post()
    assert calls == {"containers": 1, "published": ["c1"]}


def test_instagram_gives_up_without_publishing(monkeypatch, tmp_path):
    post, calls = _instagram(monkeypatch, tmp_path, rejections=99)
    with pytest.raises(meta.UploadRejected):
        post()
    assert calls == {"containers": meta.UPLOAD_ATTEMPTS, "published": []}


# ---- Instagram Login auth (graph.instagram.com + public video_url) -------------

def test_instagram_login_account_uses_explicit_secrets_and_posts_without_facebook(tmp_path, monkeypatch, capsys):
    folder = make_account(
        tmp_path,
        instagram_username="feral.footwork",
        auth="instagram_login",
        secret_prefix="",
        secrets={"IG_USER_ID": "IG_USER_ID_CHRISTIANITY", "IG_ACCESS_TOKEN": "IG_ACCESS_TOKEN_CHRISTIANITY"},
    )
    add_reel(folder, "01")
    (folder / "reels" / "01" / "cover.jpg").write_bytes(b"jpeg")
    account = load_account("dreamy", tmp_path)
    assert account.auth == "instagram_login"
    assert account.facebook is False
    assert account.secret_names() == ["IG_USER_ID_CHRISTIANITY", "IG_ACCESS_TOKEN_CHRISTIANITY"]

    monkeypatch.setenv("IG_USER_ID_CHRISTIANITY", "17841458868136012")
    monkeypatch.setenv("IG_ACCESS_TOKEN_CHRISTIANITY", "ig-login-secret")
    monkeypatch.setattr(cli, "load_account", lambda name: load_account(name, tmp_path))

    calls = []

    def ig_post(path, token, **params):
        calls.append(("post", path, token, params))
        if path.endswith("/media"):
            return {"id": "igc1"}
        if path.endswith("/media_publish"):
            return {"id": "igm1"}
        return {}

    def ig_get(path, token, **params):
        calls.append(("get", path, token, params))
        if params.get("fields") == "status_code,status":
            return {"status_code": "FINISHED"}
        if params.get("fields") == "permalink":
            return {"permalink": "https://www.instagram.com/reel/iglogin1/"}
        return {}

    monkeypatch.setattr(meta, "ig_login_post", ig_post)
    monkeypatch.setattr(meta, "ig_login_get", ig_get)

    assert cli.main(["dreamy", "next", "--check"]) == 0
    assert not any(c[1].endswith("/media_publish") for c in calls)
    assert not (folder / "state.json").exists()

    assert cli.main(["dreamy", "next"]) == 0
    create = next(c for c in calls if c[0] == "post" and c[1].endswith("/media"))
    assert create[3]["video_url"] == (
        "https://raw.githubusercontent.com/BraydenRic/ReelStudio/main/dreamy/reels/01/reel.mp4")
    assert create[3]["cover_url"] == (
        "https://raw.githubusercontent.com/BraydenRic/ReelStudio/main/dreamy/reels/01/cover.jpg")
    state = load_state(folder / "state.json")
    assert state["posted"][0]["permalink"] == "https://www.instagram.com/reel/iglogin1/"
    assert "facebook" not in state["posted"][0]
    assert "ig-login-secret" not in capsys.readouterr().out


def test_instagram_login_retries_transient_processing_error(monkeypatch):
    attempts = {"n": 0}

    def ig_post(path, token, **params):
        if path.endswith("/media"):
            attempts["n"] += 1
            return {"id": f"c{attempts['n']}"}
        return {"id": "m_ok"}

    def ig_get(path, token, **params):
        if params.get("fields") == "permalink":
            return {"permalink": "https://www.instagram.com/reel/ok/"}
        return {"status_code": "ERROR" if path == "c1" else "FINISHED", "status": "fetch retry"}

    monkeypatch.setattr(meta, "ig_login_post", ig_post)
    monkeypatch.setattr(meta, "ig_login_get", ig_get)
    res = meta.post_instagram_login_reel("ig1", "tok", "https://example.com/r.mp4", "cap",
                                         progress=lambda m: None, sleep=lambda s: None)
    assert res.permalink == "https://www.instagram.com/reel/ok/"
    assert attempts["n"] == 2


def test_wait_ignores_open_slot_on_empty_account(tmp_path, monkeypatch):
    empty = make_account(tmp_path, schedule={"timezone": "America/Los_Angeles", "post_times": ["10:30"],
                                             "min_hours_between_posts": 3})
    ready = tmp_path / "readyacct"
    (ready / "reels").mkdir(parents=True)
    (ready / "account.json").write_text(json.dumps({"posting": {
        "instagram_username": "ready.test", "secret_prefix": "READY_", "video": "reel.mp4",
        "caption": "ok", "enabled": True,
        "schedule": {"timezone": "America/Los_Angeles", "post_times": ["12:00"], "min_hours_between_posts": 3},
    }}))
    add_reel(ready, "01")

    monkeypatch.setattr(cli, "discover_accounts", lambda: ["dreamy", "readyacct"])
    monkeypatch.setattr(cli, "load_account", lambda name: load_account(name, tmp_path))
    slept = []
    args = cli.argparse.Namespace(up_to=330)
    assert cli._wait(args, now=at(16, 11, 30), sleep=slept.append) == 0
    assert slept == [30 * 60 + 30]


def test_check_mode_tests_held_reels_without_publishing_while_next_waits(fake_meta, account_on_disk, tmp_path, monkeypatch):
    (account_on_disk / "reels" / "01" / "post.json").write_text(json.dumps({"not_before": "2099-01-01T12:00"}))
    # Regular next still respects not_before and makes zero Meta API calls.
    assert cli.main(["dreamy", "next"]) == 0
    assert fake_meta == []
    assert not (account_on_disk / "state.json").exists()

    # next --check uploads and processes the held Reel without publishing or recording state.
    assert cli.main(["dreamy", "next", "--check"]) == 0
    assert any(call[0] == "post" and call[1].endswith("/media") for call in fake_meta)
    assert not any(call[1].endswith("/media_publish") for call in fake_meta)
    assert not (account_on_disk / "state.json").exists()

    # due --force respects not_before, while due --force --ignore-hold includes held accounts (and supports lists).
    out_file = tmp_path / "gh_out.txt"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out_file))
    assert cli.main(["due", "--account", "dreamy", "--force"]) == 0
    assert out_file.read_text().strip() == "accounts="
    out_file.write_text("")
    assert cli.main(["due", "--account", "dreamy,dreamy", "--force", "--ignore-hold"]) == 0
    assert out_file.read_text().strip() == "accounts=dreamy dreamy"
