"""ApyHub — image/video utilities on one key (compress, background removal,
thumbnails, GIF from video, audio extract, image-to-PDF, ...).

Free: Starter plan, 3,000 atoms/month, 1 API key, 5 requests/sec. No card.
Sign up: https://apyhub.com
Key env var: APYHUB_API_KEY (sent as the "apy-token" header)
Docs use the EU gateway: https://api.eu.apyhub.com
"""

import os

import requests

from .common import require_key

BASE_URL = "https://api.eu.apyhub.com"
SIGNUP_URL = "https://apyhub.com"


class ApyHub:
    """Thin client. Other ApyHub utilities follow the same pattern:
    POST {BASE_URL}/<service-path> with the apy-token header — find the
    exact path for each utility in the ApyHub catalog.
    """

    def __init__(self, api_key=None):
        self.api_key = api_key or require_key("APYHUB_API_KEY", "ApyHub", SIGNUP_URL)

    def _headers(self):
        return {"apy-token": self.api_key}

    def compress_image_url(self, url, compression_percentage=20, timeout=120):
        """Compress an image from a public URL.

        Returns the raw bytes of the compressed file. Costs ~30 atoms.
        """
        resp = requests.post(
            f"{BASE_URL}/apyhub/compress-images/url/download",
            params={"compression_percentage": compression_percentage},
            json={"url": url},
            headers=self._headers(),
            timeout=timeout,
        )
        resp.raise_for_status()
        return resp.content

    def compress_image_file(self, path, quality=75, target_kb=None, timeout=120):
        """Upload and compress a local image file (max 10 MB, 40 megapixels).

        Returns the raw bytes of the compressed file. Costs ~10 atoms.
        """
        if not os.path.isfile(path):
            raise FileNotFoundError(f"no such file: {path}")
        data = {"quality": str(quality)}
        if target_kb:
            data["target_kb"] = str(target_kb)
        with open(path, "rb") as fh:
            resp = requests.post(
                f"{BASE_URL}/frolic/compress-image-to-target-size/image/compress",
                files={"file": fh},
                data=data,
                headers=self._headers(),
                timeout=timeout,
            )
        resp.raise_for_status()
        return resp.content
