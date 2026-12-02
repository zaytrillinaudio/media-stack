"""Pexels — free stock photos and videos. Source footage/stills only:
use it to feed Shotstack / JSON2Video, not as a generator or editor.

Free: 200 requests/hour, 20,000 requests/month. Key is instant with an
account; free content, credit the photographer where possible.
Sign up: https://www.pexels.com/api
Key env var: PEXELS_API_KEY (sent as the "Authorization" header)
"""

import requests

from .common import require_key

BASE_URL = "https://api.pexels.com"
SIGNUP_URL = "https://www.pexels.com/api"


class Pexels:
    def __init__(self, api_key=None):
        self.api_key = api_key or require_key("PEXELS_API_KEY", "Pexels", SIGNUP_URL)

    def _headers(self):
        return {"Authorization": self.api_key}

    def search_photos(self, query, per_page=10, page=1, timeout=30):
        """Search stock photos. Returns the API response (photos list with
        src URLs in several sizes, photographer, alt text)."""
        resp = requests.get(
            f"{BASE_URL}/v1/search",
            params={"query": query, "per_page": per_page, "page": page},
            headers=self._headers(),
            timeout=timeout,
        )
        resp.raise_for_status()
        return resp.json()

    def search_videos(self, query, per_page=10, page=1, timeout=30):
        """Search stock videos. Returns the API response (videos list with
        video_files in several resolutions, duration, photographer)."""
        resp = requests.get(
            f"{BASE_URL}/v1/videos/search",
            params={"query": query, "per_page": per_page, "page": page},
            headers=self._headers(),
            timeout=timeout,
        )
        resp.raise_for_status()
        return resp.json()
