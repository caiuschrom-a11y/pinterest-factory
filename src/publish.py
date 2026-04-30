"""Publish a pin via Pinterest API v5.

Requires:
  - Pinterest Business account
  - OAuth token with pins:write scope
  - Image already uploaded somewhere reachable (S3 / Cloudflare R2)
"""

from __future__ import annotations

import os

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

API_BASE = "https://api.pinterest.com/v5"


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def create_pin(
    *, board_id: str, title: str, description: str, alt_text: str,
    image_url: str, link: str, oauth_token: str | None = None,
) -> dict:
    token = oauth_token or os.environ.get("PINTEREST_OAUTH_TOKEN")
    if not token:
        raise RuntimeError("PINTEREST_OAUTH_TOKEN not set")

    payload = {
        "board_id": board_id,
        "title": title,
        "description": description,
        "alt_text": alt_text,
        "media_source": {"source_type": "image_url", "url": image_url},
        "link": link,
    }
    with httpx.Client(timeout=30.0) as c:
        r = c.post(
            f"{API_BASE}/pins",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            json=payload,
        )
        r.raise_for_status()
        return r.json()
