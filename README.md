# Free Media Starter Stack

Free-only image/video tooling for a content pipeline. Runs on any machine with
Python 3.10+ and internet access. **No accounts are created by this library,
no keys are stored in it, no payments, no credit cards.** API keys live in
environment variables only — never in files, never in code.

## Services

| Service | What it does | Free tier |
|---|---|---|
| **ReSmush.it** | Image compression / optimization (PNG, JPG, GIF, WebP, AVIF, …) | Unlimited, no key, no sign-up; files under 5 MB |
| **ApyHub** | Image/video utilities on one key: compress, background removal, thumbnails, GIF from video, audio extract, image-to-PDF | Starter: 3,000 atoms/month, 1 key, no card |
| **Shotstack** | Cloud video editor: JSON timeline (clips, text, transitions, effects, templates) rendered in the cloud | Start: 10 credits, no card, 1080p max |
| **JSON2Video** | Programmatic video: slideshows, watermarks, resizing, voice-over, text animation | Start Free: 600 credits, watermarked, no card |
| **WaveSpeedAI** | 900+ image/video/audio models (FLUX, Seedream, Kling, Wan, Real-ESRGAN upscaler, …) via one async REST API | $1 free credit for eligible new accounts, no card |
| **Audo** | Audio/video cleanup: noise removal, voice enhancer, captions, filler/silence removal, compress/crop/resize/reframe, TTS | Free: no sign-up, no key — each tool processes the first part of a file free, a few times a day |
| **Pexels** | Free stock photos + videos — source footage | 200 requests/hour, 20,000/month; key instant with a free account |

## Layout

```
media-stack/
  README.md                  this file
  requirements.txt           requests>=2.31
  check_reachability.py      no-key probe for every service (see below)
  media_stack/
    __init__.py              package exports
    common.py                require_key() + MissingKeyError
    resmush.py               compress_image() / compress_image_to_file()
    apyhub.py                ApyHub.compress_image_url() / .compress_image_file()
    shotstack.py             Shotstack.submit_render() / .get_render() / .wait_for_render()
    json2video.py            JSON2Video.create_movie() / .get_movie() / .wait_for_movie()
    wavespeed.py             WaveSpeed.run_model() / .get_result() / .wait_for_result()
    audo.py                  try_tool() / try_tool_to_file() / list_tools() (no key)
    pexels.py                Pexels.search_photos() / .search_videos()
  examples/
    test_resmush.py          end-to-end ReSmush.it test on a real image
```

## Quickstart

```bash
git clone https://github.com/zaytrillinaudio/media-stack.git
cd media-stack
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Set whichever keys you have (free sign-ups, no card):
export APYHUB_API_KEY=<key>
export SHOTSTACK_API_KEY=<key>
export JSON2VIDEO_API_KEY=<key>
export WAVESPEED_API_KEY=<key>
export PEXELS_API_KEY=<key>

python3 check_reachability.py
python3 examples/test_resmush.py photo.jpg photo-small.jpg
```

```python
from media_stack.resmush import compress_image_to_file
out, src, dst = compress_image_to_file("flyer.jpg", "flyer-small.jpg")
print(f"{src:,} -> {dst:,} bytes")

from media_stack.audo import try_tool_to_file
# free tier, no key: denoise the first minute of a clip, 3x/day
try_tool_to_file("remove-noise", file_path="clip.mp4", out_path="clip-clean.mp4")

from media_stack.pexels import Pexels
photos = Pexels().search_photos("neon street", per_page=5)
```

Every keyed client raises a clear `MissingKeyError` when its key is absent,
naming the variable, the service, and the exact export command — it never
crashes obscurely. Audo's free tier needs no key at all.

## Reachability

`python3 check_reachability.py` probes every service. An auth error (401)
counts as reachable: the API is up and gating on a key. Verified
2026-11-27 — all 7 services reachable.

Notes:
- ApyHub's live gateway is `api.eu.apyhub.com` (the old `api.apyhub.com`
  paths return 404); the client uses the EU gateway.
- WaveSpeedAI's base is `https://api.wavespeed.ai/api/v3/<model-path>`,
  auth `Authorization: Bearer <key>`.
- Audo's free API is `POST https://audo.ai/api/try/<tool>`; the keyed REST
  API is `https://audo.ai/api/v1`.

## License

MIT — see [LICENSE](LICENSE).
