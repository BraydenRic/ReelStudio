"""Safe Pillow RGBA comment-card renderer + Instagram-spec ffmpeg video compositor.

SECURITY NOTE: Untrusted viewer usernames and comment text are NEVER passed into
ffmpeg drawtext filter expressions or shell commands. They are rendered purely as
pixels into a transparent RGBA PNG using Pillow, then overlaid via ffmpeg's static
image overlay filter (`-i overlay.png`).
"""

from __future__ import annotations

import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .firewall import sanitize_untrusted_text

OUT_W, OUT_H, OUT_FPS = 1080, 1920, 30

_BOLD_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]
_REG_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/ubuntu/Ubuntu-R.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]


def _load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def _format_likes(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 10_000:
        return f"{n / 1_000:.1f}K"
    return f"{n:,}"


def render_overlay_png(
    out_png: Path,
    *,
    day_number: int,
    waiting_mode: bool,
    username: str = "",
    comment_text: str = "",
    like_count: int = 0,
    width: int = OUT_W,
    height: int = OUT_H,
) -> Path:
    """Render a sleek frosted-glass IG-safe top comment card + subtle bottom CTA pill."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    scale = width / 1080.0

    font_badge = _load_font(_BOLD_FONT_CANDIDATES, max(16, int(28 * scale)))
    font_user = _load_font(_BOLD_FONT_CANDIDATES, max(18, int(34 * scale)))
    font_quote = _load_font(_REG_FONT_CANDIDATES, max(20, int(38 * scale)))
    font_cta = _load_font(_BOLD_FONT_CANDIDATES, max(16, int(27 * scale)))

    # Keep safely inside IG Reels UI safe zone (below top status bar, well clear of right buttons)
    margin_x = int(68 * scale)
    card_w = width - 2 * margin_x
    pad_x = int(34 * scale)
    pad_y = int(28 * scale)
    top_y = int(175 * scale)

    if waiting_mode:
        badge_left = f"DAY {day_number}  ·  0 COMMENTS YET"
        badge_right = "WAITING"
        accent = (245, 178, 66, 255)
        body_header = "NO ONE COMMENTED YET"
        body_text = "Posting this exact waiting room every day until the top comment tells the AI what to make."
        cta_text = f"TOP COMMENT IN 24H CREATES DAY {day_number + 1}"
    else:
        clean_user = "@" + sanitize_untrusted_text(username, max_len=32).lstrip("@")
        clean_quote = sanitize_untrusted_text(comment_text, max_len=115)
        badge_left = f"DAY {day_number}  ·  TOP COMMENT WON"
        badge_right = f"{_format_likes(like_count)} LIKES" if like_count > 0 else "WINNER"
        accent = (102, 232, 180, 255)
        body_header = clean_user
        body_text = f'"{clean_quote}"'
        cta_text = f"TOP COMMENT IN 24H CREATES DAY {day_number + 1}"

    wrapped = textwrap.wrap(body_text, width=36)[:3]
    line_h = int(48 * scale)
    header_h = int(46 * scale)
    badge_h = int(44 * scale)
    card_h = pad_y + badge_h + int(18 * scale) + header_h + int(10 * scale) + len(wrapped) * line_h + pad_y

    # Soft drop shadow + sleek translucent dark card with subtle crisp rim
    shadow_rect = [margin_x, top_y + int(8 * scale), margin_x + card_w, top_y + card_h + int(8 * scale)]
    draw.rounded_rectangle(shadow_rect, radius=int(28 * scale), fill=(0, 0, 0, 95))

    card_rect = [margin_x, top_y, margin_x + card_w, top_y + card_h]
    draw.rounded_rectangle(
        card_rect,
        radius=int(28 * scale),
        fill=(14, 16, 22, 212),
        outline=(255, 255, 255, 58),
        width=max(2, int(2 * scale)),
    )

    # Top accent pill + right likes counter
    cur_y = top_y + pad_y
    draw.text((margin_x + pad_x, cur_y), badge_left, font=font_badge, fill=accent)
    right_bbox = draw.textbbox((0, 0), badge_right, font=font_badge)
    right_w = right_bbox[2] - right_bbox[0]
    draw.text((margin_x + card_w - pad_x - right_w, cur_y), badge_right, font=font_badge, fill=(220, 225, 235, 225))

    # Subtle divider line
    div_y = cur_y + badge_h
    draw.line(
        [(margin_x + pad_x, div_y), (margin_x + card_w - pad_x, div_y)],
        fill=(255, 255, 255, 36),
        width=max(1, int(2 * scale)),
    )

    # Username / subheader + wrapped comment quote
    cur_y = div_y + int(18 * scale)
    draw.text((margin_x + pad_x, cur_y), body_header, font=font_user, fill=(255, 255, 255, 255))
    cur_y += header_h + int(6 * scale)
    for line in wrapped:
        draw.text((margin_x + pad_x, cur_y), line, font=font_quote, fill=(238, 241, 248, 245))
        cur_y += line_h

    # Clean bottom CTA pill positioned safely above Instagram caption bar
    cta_bbox = draw.textbbox((0, 0), cta_text, font=font_cta)
    cta_w = (cta_bbox[2] - cta_bbox[0]) + int(56 * scale)
    cta_h = int(58 * scale)
    cta_x = (width - cta_w) // 2
    cta_y = height - int(355 * scale)
    draw.rounded_rectangle(
        [cta_x, cta_y, cta_x + cta_w, cta_y + cta_h],
        radius=int(29 * scale),
        fill=(14, 16, 22, 198),
        outline=(255, 255, 255, 55),
        width=max(1, int(2 * scale)),
    )
    text_h = cta_bbox[3] - cta_bbox[1]
    draw.text(
        (cta_x + int(28 * scale), cta_y + (cta_h - text_h) // 2 - int(3 * scale)),
        cta_text,
        font=font_cta,
        fill=(255, 255, 255, 242),
    )

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png, format="PNG")
    return out_png


def _probe_video(path: Path) -> tuple[int, int, bool]:
    """Return `(width, height, has_audio)` via ffprobe."""
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "stream=codec_type,width,height", "-of", "json", str(path),
        ],
        text=True,
    )
    import json
    streams = json.loads(out).get("streams", [])
    w, h, has_audio = OUT_W, OUT_H, False
    for s in streams:
        if s.get("codec_type") == "video":
            w = int(s.get("width") or OUT_W)
            h = int(s.get("height") or OUT_H)
        elif s.get("codec_type") == "audio":
            has_audio = True
    return w, h, has_audio


def composite_reel(
    source_video: Path,
    overlay_png: Path,
    out_video: Path,
    out_cover: Path,
    *,
    target_width: int = OUT_W,
    target_height: int = OUT_H,
) -> tuple[Path, Path]:
    """Composite `overlay_png` over `source_video` and emit Instagram-spec H.264 + cover.jpg."""
    _, _, has_audio = _probe_video(source_video)
    out_video.parent.mkdir(parents=True, exist_ok=True)

    vfilter = (
        f"[0:v]scale={target_width}:{target_height}:force_original_aspect_ratio=increase:flags=lanczos,"
        f"crop={target_width}:{target_height},fps={OUT_FPS},setsar=1[base];"
        f"[1:v]scale={target_width}:{target_height}:flags=lanczos[ov];"
        f"[base][ov]overlay=0:0:format=auto[vout]"
    )

    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(source_video), "-i", str(overlay_png)]
    if has_audio:
        filter_complex = f"{vfilter};[0:a]loudnorm=I=-16.5:TP=-1.5:LRA=11,aresample=48000[aout]"
        cmd += ["-filter_complex", filter_complex, "-map", "[vout]", "-map", "[aout]"]
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]
        cmd += ["-filter_complex", vfilter, "-map", "[vout]", "-map", "2:a", "-shortest"]

    cmd += [
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-maxrate", "18M", "-bufsize", "9M",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        str(out_video),
    ]
    subprocess.run(cmd, check=True)

    # Extract crisp 9:16 cover frame at t=1.2s (or fallback to t=0.0s for very short clips)
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-v", "error", "-y",
            "-ss", "1.2", "-i", str(out_video),
            "-frames:v", "1", "-q:v", "2", str(out_cover),
        ],
        check=True,
    )
    if not out_cover.exists() or out_cover.stat().st_size < 1000:
        subprocess.run(
            [
                "ffmpeg", "-nostdin", "-v", "error", "-y",
                "-i", str(out_video), "-frames:v", "1", "-q:v", "2", str(out_cover),
            ],
            check=True,
        )
    return out_video, out_cover
