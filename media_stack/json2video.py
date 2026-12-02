"""JSON2Video — create/edit videos programmatically (watermarks, resizing,
slideshows, voice-over, text animations).

Free: Start Free, 600 credits, no credit card. 1 credit = 1 second of video
(about 10 free minutes). Free-plan videos are watermarked.
Sign up: https://json2video.com
Key env var: JSON2VIDEO_API_KEY (sent as the "x-api-key" header)
"""

import time

import requests

from .common import require_key

BASE_URL = "https://api.json2video.com"
SIGNUP_URL = "https://json2video.com"


class JSON2Video:
    def __init__(self, api_key=None):
        self.api_key = api_key or require_key("JSON2VIDEO_API_KEY", "JSON2Video", SIGNUP_URL)

    def _headers(self):
        return {"x-api-key": self.api_key, "Content-Type": "application/json"}

    def create_movie(self, movie, timeout=30):
        """Create a movie. `movie` is the JSON2Video movie object
        (see https://json2video.com/docs). Returns the API response."""
        resp = requests.post(f"{BASE_URL}/v2/movies", json=movie, headers=self._headers(), timeout=timeout)
        resp.raise_for_status()
        return resp.json()

    def get_movie(self, movie_id, timeout=30):
        """Get a movie's status. Response has status (pending/processing/done)
        and, when done, a url for the finished video."""
        resp = requests.get(f"{BASE_URL}/v2/movies/{movie_id}", headers=self._headers(), timeout=timeout)
        resp.raise_for_status()
        return resp.json()

    def wait_for_movie(self, movie_id, poll_seconds=5, timeout_seconds=600):
        """Poll until the movie is done or errored. Returns the final response."""
        deadline = time.time() + timeout_seconds
        while True:
            data = self.get_movie(movie_id)
            if data.get("status") in ("done", "error"):
                return data
            if time.time() > deadline:
                raise TimeoutError(
                    f"movie {movie_id} did not finish within {timeout_seconds}s "
                    f"(last status: {data.get('status')})"
                )
            time.sleep(poll_seconds)
