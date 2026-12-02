"""Shotstack — cloud video editing API: a JSON timeline (clips, text,
transitions, effects, templates) rendered in the cloud.

Free: Start plan, 10 credits, no credit card, 1080p max.
Sign up: https://shotstack.io
Key env var: SHOTSTACK_API_KEY (sent as the "x-api-key" header)
Docs: https://shotstack.io/docs/api/
"""

import time

import requests

from .common import require_key

BASE_URL = "https://api.shotstack.io"
SIGNUP_URL = "https://shotstack.io"


class Shotstack:
    def __init__(self, api_key=None, environment="stage"):
        self.api_key = api_key or require_key("SHOTSTACK_API_KEY", "Shotstack", SIGNUP_URL)
        self.environment = environment

    def _headers(self):
        return {"x-api-key": self.api_key, "Content-Type": "application/json"}

    def _url(self, path):
        return f"{BASE_URL}/{self.environment}{path}"

    def submit_render(self, timeline, output=None, timeout=30):
        """Submit a render. Returns the render id."""
        body = {"timeline": timeline}
        if output:
            body["output"] = output
        resp = requests.post(self._url("/render"), json=body, headers=self._headers(), timeout=timeout)
        resp.raise_for_status()
        return resp.json()["response"]["id"]

    def get_render(self, render_id, timeout=30):
        """Get render status. Response has status (queued/fetching/rendering/done/failed)
        and, when done, url for the finished video."""
        resp = requests.get(self._url(f"/render/{render_id}"), headers=self._headers(), timeout=timeout)
        resp.raise_for_status()
        return resp.json()["response"]

    def wait_for_render(self, render_id, poll_seconds=5, timeout_seconds=600):
        """Poll until the render is done or failed. Returns the final response."""
        deadline = time.time() + timeout_seconds
        while True:
            data = self.get_render(render_id)
            if data.get("status") in ("done", "failed"):
                return data
            if time.time() > deadline:
                raise TimeoutError(
                    f"render {render_id} did not finish within {timeout_seconds}s "
                    f"(last status: {data.get('status')})"
                )
            time.sleep(poll_seconds)
