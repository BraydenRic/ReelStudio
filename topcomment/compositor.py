"""Clean native-Instagram Pillow RGBA overlay renderer + Instagram-spec ffmpeg compositor.

Design philosophy (zero clunky dark SaaS boxes):
- Waiting Day (0 comments): Crisp, minimal floating white editorial typography with a soft
  diffused shadow (`Day 1` + `Top comment makes tomorrow's AI video`). Readable in 0.4s.
- Winning Comment Day (Day 2+): Authentic native Instagram white "Reply to comment" sticker
  bubble (`Reply to @username's comment` + bold quote + subtle Day N pill above).

SECURITY NOTE: Untrusted viewer usernames and comment text are NEVER passed into
ffmpeg drawtext filter expressions or shell commands. They are rendered purely as
pixels into a transparent RGBA PNG using Pillow, then overlaid via `-i overlay.png`.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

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


def _draw_centered_shadow_text(
    img: Image.Image,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    fill: tuple[int, int, int, int],
    *,
    shadow_alpha: int = 165,
    shadow_blur: int = 10,
    shadow_offset: int = 4,
) -> int:
    """Draw centered text with a smooth blurred drop shadow (clean native Reels look)."""
    w, h = img.size
    tmp_draw = ImageDraw.Draw(img)
    bbox = tmp_draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (w - tw) // 2

    shadow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow_layer)
    sdraw.text((x, y + shadow_offset), text, font=font, fill=(0, 0, 0, shadow_alpha))
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=shadow_blur))
    img.alpha_composite(shadow_layer)

    draw = ImageDraw.Draw(img)
    draw.text((x, y), text, font=font, fill=fill)
    return th


def _wrap_by_pixels(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    max_width: int,
    max_lines: int = 3,
) -> list[str]:
    """Wrap text strictly within `max_width` pixels so long/CAPS comments never clip."""
    words = text.split()
    if not words:
        return []
    lines: list[str] = []
    cur = ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textbbox((0, 0), trial, font=font)[2] <= max_width:
            cur = trial
            continue
        if cur:
            lines.append(cur)
            if len(lines) >= max_lines:
                return lines
            cur = ""
        # Handle single ultra-long word cleanly
        if draw.textbbox((0, 0), word, font=font)[2] <= max_width:
            cur = word
        else:
            chunk = ""
            for ch in word:
                if draw.textbbox((0, 0), chunk + ch, font=font)[2] <= max_width:
                    chunk += ch
                else:
                    if chunk:
                        lines.append(chunk)
                        if len(lines) >= max_lines:
                            return lines
                    chunk = ch
            cur = chunk
    if cur and len(lines) < max_lines:
        lines.append(cur)
    return lines[:max_lines]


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
    """Render clean native-Instagram overlay PNG (floating typography or white reply sticker)."""
    del like_count  # Intentionally omitted from visual overlay for clean native IG look
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    scale = width / 1080.0

    if waiting_mode:
        # Subtle top readability scrim (zero clunky box) so white text stays crisp over bright ceilings/skies
        scrim_h = int(520 * scale)
        scrim = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(scrim)
        for y in range(scrim_h):
            t = 1.0 - (y / scrim_h)
            a = int(115 * (t * t))
            if a > 0:
                sdraw.line([(0, y), (width, y)], fill=(0, 0, 0, a))
        img.alpha_composite(scrim)

        # Ultra-clean floating native Reels hook — sits cleanly in top safe zone above ceiling light strip
        font_day = _load_font(_BOLD_FONT_CANDIDATES, max(28, int(58 * scale)))
        font_sub = _load_font(_BOLD_FONT_CANDIDATES, max(20, int(38 * scale)))

        cur_y = int(172 * scale)
        day_label = f"Day {day_number}"
        h1 = _draw_centered_shadow_text(
            img, cur_y, day_label, font_day, (255, 255, 255, 255),
            shadow_alpha=210, shadow_blur=int(12 * scale), shadow_offset=int(4 * scale),
        )
        cur_y += h1 + int(18 * scale)

        headline_lines = [
            "Top comment makes",
            "tomorrow's video.",
        ]
        for line in headline_lines:
            lh = _draw_centered_shadow_text(
                img, cur_y, line, font_sub, (255, 255, 255, 252),
                shadow_alpha=205, shadow_blur=int(10 * scale), shadow_offset=int(3 * scale),
            )
            cur_y += lh + int(8 * scale)
    else:
        # Authentic native Instagram white comment-reply sticker + crisp minimal Day N header
        font_day_pill = _load_font(_BOLD_FONT_CANDIDATES, max(16, int(28 * scale)))
        font_reply_hdr = _load_font(_REG_FONT_CANDIDATES, max(16, int(26 * scale)))
        font_quote = _load_font(_BOLD_FONT_CANDIDATES, max(20, int(35 * scale)))

        clean_user = sanitize_untrusted_text(username, max_len=32).lstrip("@")
        is_anon = (not clean_user) or clean_user.lower() in {"anonymous_winner", "viewer"}
        clean_quote = sanitize_untrusted_text(comment_text, max_len=115)
        hdr_text = "Top comment" if is_anon else f"Reply to {clean_user}'s comment"

        # Subtle floating "Day N" label above the sticker (no like-count clutter)
        day_y = int(185 * scale)
        _draw_centered_shadow_text(
            img, day_y, f"Day {day_number}", font_day_pill, (255, 255, 255, 245),
            shadow_alpha=175, shadow_blur=int(8 * scale), shadow_offset=int(3 * scale),
        )

        # Native white IG comment-reply bubble (pixel-exact wrapping, centered, clear of right UI)
        pad_x = int(34 * scale)
        pad_y = int(24 * scale)
        avatar_d = int(52 * scale)
        gap_x = int(18 * scale)
        max_bubble_w = width - int(156 * scale)
        max_text_w = max_bubble_w - (pad_x * 2 + avatar_d + gap_x + int(8 * scale))

        tmp_draw = ImageDraw.Draw(img)
        wrapped = _wrap_by_pixels(tmp_draw, clean_quote, font_quote, max_text_w, max_lines=3)
        hdr_w = tmp_draw.textbbox((0, 0), hdr_text, font=font_reply_hdr)[2]
        max_line_w = max((tmp_draw.textbbox((0, 0), ln, font=font_quote)[2] for ln in wrapped), default=200)
        text_col_w = min(max_text_w, max(hdr_w, max_line_w))
        bubble_w = min(max_bubble_w, pad_x * 2 + avatar_d + gap_x + text_col_w + int(10 * scale))
        bubble_w = max(bubble_w, int(520 * scale))

        line_h = int(44 * scale)
        hdr_h = int(34 * scale)
        bubble_h = pad_y * 2 + hdr_h + int(8 * scale) + max(1, len(wrapped)) * line_h
        bx = (width - bubble_w) // 2
        by = day_y + int(48 * scale)
        radius = int(26 * scale)

        # Soft diffused drop shadow behind the white IG reply sticker
        shadow_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(shadow_layer)
        sdraw.rounded_rectangle(
            [bx, by + int(8 * scale), bx + bubble_w, by + bubble_h + int(8 * scale)],
            radius=radius,
            fill=(0, 0, 0, 115),
        )
        shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=int(14 * scale)))
        img.alpha_composite(shadow_layer)

        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle(
            [bx, by, bx + bubble_w, by + bubble_h],
            radius=radius,
            fill=(255, 255, 255, 246),
        )

        # Crisp minimal avatar circle (speech bubble icon if anonymous, or commenter's initial)
        ax = bx + pad_x
        ay = by + pad_y + int(4 * scale)
        draw.ellipse([ax, ay, ax + avatar_d, ay + avatar_d], fill=(32, 36, 46, 255))
        if is_anon:
            # Minimal native white comment-bubble glyph centered inside dark avatar badge
            bw = int(avatar_d * 0.54)
            bh = int(avatar_d * 0.40)
            bx0 = ax + (avatar_d - bw) // 2
            by0 = ay + (avatar_d - bh) // 2 - int(2 * scale)
            draw.rounded_rectangle(
                [bx0, by0, bx0 + bw, by0 + bh],
                radius=max(3, int(6 * scale)),
                fill=(255, 255, 255, 255),
            )
            tail_x = bx0 + int(bw * 0.24)
            tail_y = by0 + bh - int(1 * scale)
            draw.polygon(
                [
                    (tail_x, tail_y),
                    (tail_x + int(8 * scale), tail_y),
                    (tail_x - int(2 * scale), tail_y + int(7 * scale)),
                ],
                fill=(255, 255, 255, 255),
            )
        else:
            initial = (clean_user[:1] or "?").upper()
            ib = draw.textbbox((0, 0), initial, font=font_day_pill)
            draw.text(
                (ax + (avatar_d - (ib[2] - ib[0])) // 2, ay + (avatar_d - (ib[3] - ib[1])) // 2 - int(3 * scale)),
                initial,
                font=font_day_pill,
                fill=(255, 255, 255, 255),
            )

        tx = ax + avatar_d + gap_x
        ty = by + pad_y
        draw.text((tx, ty), hdr_text, font=font_reply_hdr, fill=(115, 120, 130, 255))
        ty += hdr_h + int(6 * scale)
        for line in wrapped:
            draw.text((tx, ty), line, font=font_quote, fill=(18, 20, 24, 255))
            ty += line_h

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
