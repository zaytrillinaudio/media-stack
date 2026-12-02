"""Audo — audio/video cleanup and editing (noise removal, voice enhancer,
captions, filler/silence removal, video compressor/crop/resize/reframe/blur,
text-to-speech, voice cloning, ...).

Free: $0, NO sign-up, NO key. Send a file to POST https://audo.ai/api/try/<tool>
and get the result back. Each tool processes the first part of a file free,
a few times a day (e.g. remove-noise: first minute, 3x/day; media-info and
key-bpm: whole file, 5x/day). The website and the API share one daily count
per visitor. Docs: https://audo.ai/api

With an API key (optional, AUDO_API_KEY) the same tools run whole files on
credits via https://audo.ai/api/v1 — this module never uses a key unless one
is passed, and keyed calls always send free=true unless allow_paid=True,
so it can never spend credits by accident.
"""

import os
import time

import requests

TRY_BASE = "https://audo.ai/api/try"
V1_BASE = "https://audo.ai/api/v1"
DOCS_URL = "https://audo.ai/api"
USER_AGENT = "media-stack/1.0 (free-tier client)"

# Tool name -> free coverage, from https://audo.ai/api (free limits table).
FREE_LIMITS = {
    "remove-noise": "first minute, 3/day",
    "enhance-voice": "first minute, 3/day",
    "split-stems": "first 45 seconds, 3/day",
    "separate-vocals": "first 45 seconds, 3/day",
    "separate-scene": "first 45 seconds, 3/day",
    "transcribe": "first minute, 3/day",
    "align-script": "first minute, 3/day",
    "cut": "first 3 minutes, 3/day",
    "remove-silence": "first 3 minutes, 3/day",
    "loudness": "first 3 minutes, 3/day",
    "convert": "first 3 minutes, 3/day",
    "join": "first 3 minutes, 3/day",
    "swap-audio": "first 2 minutes, 3/day",
    "media-info": "whole file, 5/day",
    "remove-fillers": "first minute, 3/day",
    "censor-audio": "first minute, 3/day",
    "audio-translator": "first minute, 3/day",
    "translate-subtitles": "up to 1,000 chars (3 langs), 3/day",
    "find-highlights": "first minute, 3/day",
    "shorten-transcript": "first minute, 1/day",
    "show-notes": "first minute, 3/day",
    "level-speakers": "first 3 minutes, 3/day",
    "mix": "first 3 minutes, 3/day",
    "speed-pitch": "first 3 minutes, 3/day",
    "key-bpm": "whole file, 5/day",
    "reverse": "first 3 minutes, 3/day",
    "mute-video": "first 2 minutes, 3/day",
    "mov-to-mp4": "first 2 minutes, 3/day",
    "video-compressor": "first 2 minutes, 3/day",
    "crop-video": "first 2 minutes, 3/day",
    "resize-video": "first 2 minutes, 3/day",
    "reverse-video": "first 2 minutes, 3/day",
    "loop-video": "first 2 minutes, 3/day",
    "get-frame": "1 job, 10/day",
    "video-to-gif": "first minute, 3/day",
    "add-captions": "first 30 seconds, 3/day",
    "audio-to-video": "first 2 minutes, 3/day",
    "add-overlay": "first 2 minutes, 3/day",
    "reframe-plan": "first 2 minutes, 3/day",
    "reframe-video": "first 2 minutes, 3/day",
    "blur-video": "first minute, 3/day",
    "text-to-speech": "up to 200 chars, 1/day",
    "speak-subtitles": "up to 300 chars, 2/day",
    "voice-cloning": "up to 200 chars, 2/day",
    "voice-changer": "first 10 seconds, 1/day",
    "sound-effect-generator": "up to 5 s, 1/day",
    "voice-design": "1 design (3 previews), 1/day",
    "generate-music": "1 track of 30 seconds, 1/day",
    "separate-sound": "first 20 seconds, 3/day",
    "dub-audio": "first 30 seconds, 2/day",
}


def list_tools(timeout=30):
    """List every tool with its id, price, billing unit and free allowance.
    No API key required."""
    resp = requests.get(
        f"{V1_BASE}/tools", headers={"User-Agent": USER_AGENT}, timeout=timeout
    )
    resp.raise_for_status()
    return resp.json()["data"]


def try_tool(tool, file_path=None, url=None, timeout=120, extra_fields=None):
    """Run a tool on the FREE tier (no key, no account).

    Pass file_path for a local file (multipart upload, up to 100 MB) or url
    for a public HTTPS link. extra_fields holds tool options (same names as
    the tool's inputs; numbers/booleans as text, arrays as JSON).

    Returns (status_code, content_type, body_bytes, headers). The response
    is one of:
      - 200 + media/JSON: the result itself (check Content-Type first).
      - 202: still running — headers/body carry a job link to poll
        (/api/try/jobs/<job_id>?t=<token>, valid 1 hour).
      - 429: free uses exhausted for today; the JSON says when it resets
        and may include a finishUrl to pay from $5 for the whole file.
    """
    if not file_path and not url:
        raise ValueError("pass file_path or url")
    if file_path and not os.path.isfile(file_path):
        raise FileNotFoundError(f"no such file: {file_path}")
    data = dict(extra_fields or {})
    files = None
    if file_path:
        files = {"file": open(file_path, "rb")}
    else:
        data["url"] = url
    try:
        resp = requests.post(
            f"{TRY_BASE}/{tool}",
            files=files,
            data=data,
            headers={"User-Agent": USER_AGENT},
            timeout=timeout,
        )
    finally:
        if files:
            files["file"].close()
    return resp.status_code, resp.headers.get("Content-Type", ""), resp.content, resp.headers


def try_tool_to_file(tool, file_path=None, url=None, out_path=None, timeout=120, extra_fields=None):
    """Run a free-tier tool and save the result to out_path when it is media.

    Returns (out_path_or_None, status_code, content_type). When the result
    is JSON (transcript, media info) or a 202, nothing is saved and the
    caller should inspect the body via try_tool() instead.
    """
    status, content_type, body, _headers = try_tool(
        tool, file_path=file_path, url=url, timeout=timeout, extra_fields=extra_fields
    )
    if status == 200 and content_type and not content_type.startswith("application/json"):
        if out_path is None:
            raise ValueError("out_path is required when the result is a media file")
        with open(out_path, "wb") as fh:
            fh.write(body)
        return out_path, status, content_type
    return None, status, content_type


def poll_try_job(job_url, poll_seconds=3, timeout_seconds=300):
    """Poll a /api/try/jobs/<id>?t=<token> link until it returns a final
    result (200) or fails. Returns (status_code, content_type, body_bytes)."""
    deadline = time.time() + timeout_seconds
    while True:
        resp = requests.get(job_url, headers={"User-Agent": USER_AGENT}, timeout=60)
        if resp.status_code != 202:
            return resp.status_code, resp.headers.get("Content-Type", ""), resp.content
        if time.time() > deadline:
            raise TimeoutError(f"job {job_url} did not finish within {timeout_seconds}s")
        time.sleep(poll_seconds)
