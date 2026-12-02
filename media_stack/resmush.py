"""ReSmush.it — free image compression. No key, no sign-up, no account.

POST https://api.resmush.it/ws.php with a multipart file upload.
Response JSON: {"src_size": int, "dest_size": int, "dest": "<url>", ...}
The compressed file is fetched from the returned "dest" URL.

Limits (vendor): files under 5 MB, personal use only. GET mode only works
for publicly reachable image URLs; local files must be POST-uploaded.
"""

import os

import requests

WS_URL = "https://api.resmush.it/ws.php"


def compress_image(path, quality=92, timeout=180):
    """Compress a local image file.

    Returns (dest_url, src_size_bytes, dest_size_bytes).
    """
    if not os.path.isfile(path):
        raise FileNotFoundError(f"no such file: {path}")
    with open(path, "rb") as fh:
        resp = requests.post(
            WS_URL, files={"files": fh}, data={"qlty": str(quality)}, timeout=timeout
        )
    resp.raise_for_status()
    data = resp.json()
    if "error" in data:
        raise RuntimeError(f"ReSmush.it error: {data['error']}")
    return data["dest"], int(data["src_size"]), int(data["dest_size"])


def compress_image_to_file(path, out_path, quality=92, timeout=180):
    """Compress a local image and save the result to out_path.

    Returns (out_path, src_size_bytes, dest_size_bytes).
    """
    dest_url, src_size, dest_size = compress_image(path, quality=quality, timeout=timeout)
    resp = requests.get(dest_url, timeout=timeout)
    resp.raise_for_status()
    with open(out_path, "wb") as fh:
        fh.write(resp.content)
    return out_path, src_size, dest_size
