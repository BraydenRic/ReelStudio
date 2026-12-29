"""Official Google Gemini video generator: Omni 1.2 Flash (primary) + Veo 3.1 Fast (fallback).

Uses the official `google-genai` SDK with GEMINI_API_KEY (funded by Google AI Ultra
monthly GenAI developer credits). Runs 100% in the cloud (GitHub Actions, PC off).
Raises VideoRefusedError when safety policy refuses a prompt so the pipeline can
fall back to the #2 top-liked comment.
"""

from __future__ import annotations

import base64
import os
import time
from pathlib import Path


class VideoGenError(RuntimeError):
    """Transient or configuration error calling the Gemini video API."""


class VideoRefusedError(VideoGenError):
    """Model safety filter refused the prompt (caller should try next comment)."""


NEGATIVE_PROMPT = (
    "on-screen text, subtitles, captions, watermarks, logos, distorted anatomy, "
    "blurry, slow motion, frozen frames, glitch artifacts"
)


def _is_safety_error(msg: str) -> bool:
    low = msg.lower()
    return any(w in low for w in ("safety", "policy", "blocked", "prohibited", "rai", "filtered", "unsafe"))


def _generate_omni(
    client,
    prompt: str,
    out_path: Path,
    *,
    model: str,
    duration_seconds: int,
    resolution: str,
    progress=print,
) -> Path:
    """Generate a 9:16 native-audio clip via `models/gemini-omni-1.2-flash` Interactions API (v1beta)."""
    progress(f"submitting Omni request ({model}, 9:16, {resolution}, {duration_seconds}s)")
    # Try full 9:16 + resolution format first; if the SDK/server rejects extra response_format keys,
    # retry with the minimal AI Studio `{'type': 'video', 'duration': ...}` payload.
    try:
        interaction = client.interactions.create(
            model=model,
            input=prompt,
            generation_config={"max_output_tokens": 65536},
            response_modalities=["video"],
            response_format={
                "type": "video",
                "aspect_ratio": "9:16",
                "resolution": resolution,
                "duration": f"{duration_seconds}s",
            },
        )
    except Exception as exc:
        if "aspect_ratio" in str(exc) or "resolution" in str(exc) or "Extra inputs" in str(exc) or "unexpected" in str(exc).lower():
            progress(f"retrying Omni with minimal response_format ({exc})")
            interaction = client.interactions.create(
                model=model,
                input=f"Vertical 9:16 portrait video. {prompt}",
                generation_config={"max_output_tokens": 65536},
                response_modalities=["video"],
                response_format={
                    "type": "video",
                    "duration": f"{duration_seconds}s",
                },
            )
        else:
            raise
    out_path.parent.mkdir(parents=True, exist_ok=True)
    for step in getattr(interaction, "steps", None) or []:
        if getattr(step, "type", None) != "model_output" or not getattr(step, "content", None):
            continue
        for part in step.content:
            if getattr(part, "type", None) == "video":
                data = getattr(part, "data", None)
                if data:
                    raw = base64.b64decode(data) if isinstance(data, str) else bytes(data)
                    out_path.write_bytes(raw)
                    if out_path.stat().st_size >= 10_000:
                        progress(f"Omni video saved -> {out_path.name} ({out_path.stat().st_size / 1_000_000:.1f} MB)")
                        return out_path
                uri = getattr(part, "uri", None) or getattr(part, "file", None)
                if uri:
                    client.files.download(file=uri, destination=str(out_path))
                    if out_path.exists() and out_path.stat().st_size >= 10_000:
                        progress(f"Omni video downloaded -> {out_path.name} ({out_path.stat().st_size / 1_000_000:.1f} MB)")
                        return out_path
    raise VideoRefusedError("Omni returned no video output (likely filtered by content safety)")


def _generate_veo(
    client,
    prompt: str,
    out_path: Path,
    *,
    model: str,
    duration_seconds: int,
    resolution: str,
    poll_seconds: int,
    timeout_seconds: int,
    progress=print,
) -> Path:
    """Generate a 9:16 native-audio clip via Google Veo 3.1 long-running operation."""
    from google.genai import types

    progress(f"submitting Veo request ({model}, 9:16, {resolution}, {duration_seconds}s)")
    operation = client.models.generate_videos(
        model=model,
        prompt=prompt,
        config=types.GenerateVideosConfig(
            aspect_ratio="9:16",
            duration_seconds=min(8, duration_seconds),
            resolution=resolution,
            negative_prompt=NEGATIVE_PROMPT,
        ),
    )
    deadline = time.monotonic() + timeout_seconds
    while not operation.done:
        if time.monotonic() >= deadline:
            raise VideoGenError(f"Veo timed out after {timeout_seconds}s")
        time.sleep(poll_seconds)
        operation = client.operations.get(operation)

    if getattr(operation, "error", None):
        msg = str(operation.error)
        if _is_safety_error(msg):
            raise VideoRefusedError(f"Veo safety filter refused prompt: {msg}")
        raise VideoGenError(f"Veo operation failed: {msg}")

    resp = getattr(operation, "response", None)
    videos = getattr(resp, "generated_videos", None) or []
    if not videos:
        rai_reasons = getattr(resp, "rai_media_filtered_reasons", None)
        raise VideoRefusedError(f"Veo returned 0 videos (filtered: {rai_reasons})")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    client.files.download(file=videos[0].video, destination=str(out_path))
    if not out_path.exists() or out_path.stat().st_size < 10_000:
        raise VideoGenError("downloaded Veo video is missing or empty")
    progress(f"Veo video saved -> {out_path.name} ({out_path.stat().st_size / 1_000_000:.1f} MB)")
    return out_path


def generate_video(
    prompt: str,
    out_path: Path,
    *,
    model: str = "models/gemini-omni-1.2-flash",
    fallback_model: str | None = "veo-3.1-fast-generate-preview",
    resolution: str = "720p",
    duration_seconds: int = 8,
    poll_seconds: int = 15,
    timeout_seconds: int = 600,
    progress=print,
) -> tuple[Path, str]:
    """Generate a 9:16 native-audio video using Omni 1.2 Flash (fallback: Veo 3.1 Fast)."""
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise VideoGenError("GEMINI_API_KEY is not set")

    from google import genai
    client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})

    models_to_try = [model]
    if fallback_model and fallback_model != model:
        models_to_try.append(fallback_model)

    last_err: Exception | None = None
    for idx, active_model in enumerate(models_to_try):
        try:
            if "omni" in active_model.lower():
                saved = _generate_omni(
                    client, prompt, out_path,
                    model=active_model, duration_seconds=duration_seconds,
                    resolution=resolution, progress=progress,
                )
            else:
                saved = _generate_veo(
                    client, prompt, out_path,
                    model=active_model, duration_seconds=duration_seconds,
                    resolution=resolution, poll_seconds=poll_seconds,
                    timeout_seconds=timeout_seconds, progress=progress,
                )
            return saved, active_model
        except VideoRefusedError:
            # Never retry a safety refusal on another model — caller falls back to #2 comment
            raise
        except Exception as exc:
            if _is_safety_error(str(exc)):
                raise VideoRefusedError(f"safety refusal: {exc}") from None
            last_err = exc
            if idx + 1 < len(models_to_try):
                progress(f"{active_model} failed ({exc}); falling back to {models_to_try[idx + 1]}")
                continue
            raise VideoGenError(f"video generation failed: {last_err}") from None

    raise VideoGenError(f"video generation failed: {last_err}")
