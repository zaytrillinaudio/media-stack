"""No-key reachability probe for every service in the stack.

An auth error (401/403) counts as REACHABLE — the API is up and gating on
a key. A DNS failure, connection error or 404 on a real endpoint does not.

Run from the stack directory:
    python3 check_reachability.py
"""

import requests

# (name, method, url, json_body, headers, expected_statuses)
PROBES = [
    ("ReSmush.it", "GET", "https://api.resmush.it/ws.php", None, {}, {200}),
    (
        "ApyHub",
        "POST",
        "https://api.eu.apyhub.com/apyhub/compress-images/url/download?compression_percentage=20",
        {"url": "https://example.com/x.jpg"},
        {"Content-Type": "application/json"},
        {401},
    ),
    (
        "Shotstack",
        "POST",
        "https://api.shotstack.io/stage/render",
        {},
        {"Content-Type": "application/json"},
        {401},
    ),
    (
        "JSON2Video",
        "POST",
        "https://api.json2video.com/v2/movies",
        {},
        {"Content-Type": "application/json"},
        {401, 403},
    ),
    (
        "WaveSpeedAI",
        "POST",
        "https://api.wavespeed.ai/api/v3/wavespeed-ai/real-esrgan",
        {"image": "https://example.com/x.jpg"},
        {"Content-Type": "application/json"},
        {401},
    ),
    ("Audo", "GET", "https://audo.ai/api/v1/tools", None, {}, {200}),
    (
        "Pexels",
        "GET",
        "https://api.pexels.com/v1/search?query=test&per_page=1",
        None,
        {},
        {401},
    ),
]


def main():
    print(f"{'Service':<12} {'HTTP':<6} {'Result':<10} Body (truncated)")
    print("-" * 90)
    failures = 0
    for name, method, url, body, headers, ok_statuses in PROBES:
        try:
            resp = requests.request(method, url, json=body, headers=headers, timeout=25)
            snippet = resp.text.strip().replace("\n", " ")[:100]
            status = "OK" if resp.status_code in ok_statuses else "UNEXPECTED"
            if status != "OK":
                failures += 1
            print(f"{name:<12} {resp.status_code:<6} {status:<10} {snippet}")
        except requests.RequestException as exc:
            failures += 1
            print(f"{name:<12} {'ERR':<6} {'FAILED':<10} {exc}")
    print("-" * 90)
    print("ALL REACHABLE" if failures == 0 else f"{failures} service(s) NOT verified reachable")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
