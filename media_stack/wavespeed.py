"""WaveSpeedAI — generate images, video and audio from 900+ open and
commercial models (FLUX, Seedream, Kling, Wan, Real-ESRGAN upscaler, ...)
through one async REST API.

Free: $1 in free credits for eligible new accounts, no card required.
After that, pay-per-use (images $0.019–$0.126 each, video $0.02–$0.162/sec).
Sign up: https://wavespeed.ai
Key env var: WAVESPEED_API_KEY (sent as "Authorization: Bearer <key>")
Docs: https://wavespeed.ai/docs
"""

import time

import requests

from .common import require_key

BASE_URL = "https://api.wavespeed.ai"
SIGNUP_URL = "https://wavespeed.ai"


class WaveSpeed:
    def __init__(self, api_key=None):
        self.api_key = api_key or require_key("WAVESPEED_API_KEY", "WaveSpeedAI", SIGNUP_URL)

    def _headers(self):
        return {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}

    def run_model(self, model_path, inputs, timeout=60):
        """Submit a task. model_path is like "wavespeed-ai/real-esrgan" or
        "wavespeed-ai/flux-kontext-pro" (see the model pages on wavespeed.ai
        for the exact path and input schema). Returns the prediction id."""
        resp = requests.post(
            f"{BASE_URL}/api/v3/{model_path}", json=inputs, headers=self._headers(), timeout=timeout
        )
        resp.raise_for_status()
        return resp.json()["data"]["id"]

    def get_result(self, prediction_id, timeout=30):
        """Get a prediction's result. Response data has status
        (created/processing/completed/failed) and, when completed, outputs."""
        resp = requests.get(
            f"{BASE_URL}/api/v3/predictions/{prediction_id}/result",
            headers=self._headers(),
            timeout=timeout,
        )
        resp.raise_for_status()
        return resp.json()["data"]

    def wait_for_result(self, prediction_id, poll_seconds=2, timeout_seconds=600):
        """Poll until the prediction completes or fails. Returns the final data."""
        deadline = time.time() + timeout_seconds
        while True:
            data = self.get_result(prediction_id)
            if data.get("status") in ("completed", "failed"):
                return data
            if time.time() > deadline:
                raise TimeoutError(
                    f"prediction {prediction_id} did not finish within {timeout_seconds}s "
                    f"(last status: {data.get('status')})"
                )
            time.sleep(poll_seconds)
