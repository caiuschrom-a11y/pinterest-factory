"""Generate Pinterest pin metadata via Qwen.

For each pin we need:
  - Image (operator runs the image-prompt through Midjourney/Flux/SDXL)
  - Pinterest title (100 chars, keyword-stuffed but readable)
  - Description (500 chars, keyword-rich, ends with a question or CTA)
  - Alt text (descriptive, SEO-friendly)
  - Board name (the right group board for the topic)
  - Destination URL (the affiliate link or blog post target)
"""

from __future__ import annotations

import json
from dataclasses import dataclass

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

DEFAULT_BASE_URL = "http://localhost:11434/v1"
DEFAULT_MODEL = "qwen3-30b"


@dataclass
class PinSet:
    title: str
    description: str
    alt_text: str
    board_suggestion: str
    image_prompt: str
    aspect_ratio: str = "2:3"


PROMPT = """You generate Pinterest pin metadata + image prompts. Pinterest is dominant in
2026 for affiliate-content traffic to recipes, home, fashion, fitness, and parenting niches.

Output STRICT JSON:
{
  "title": "<= 100 chars; keyword-rich; reads naturally",
  "description": "<= 500 chars; ends with question or CTA; uses 1-3 hashtags",
  "alt_text": "literal description of the image for accessibility + SEO",
  "board_suggestion": "what board this should pin to",
  "image_prompt": "prompt for SDXL/Flux/Midjourney; include lighting + composition",
  "aspect_ratio": "2:3"
}

Rules:
- Pinterest aspect ratio sweet spot: 2:3 (1000x1500). 1:1 OK for some niches.
- NEVER stuff hashtags. Pinterest deprioritizes 4+ hashtags.
- Title: front-load the primary keyword. "Easy Sheet Pan Dinners for Busy Weeknights"
  beats "Try These Easy Sheet Pan Dinners".
- Description: include the search phrase the user would type, not the brand name.
- Image prompts: avoid faces (image-gen failure mode). Show product/scene/ingredients.
"""


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def pin_metadata(*, topic: str, niche: str, blog_url: str | None = None,
                  client: OpenAI | None = None) -> PinSet:
    c = client or OpenAI(base_url=DEFAULT_BASE_URL, api_key="lm-studio")
    user = f"""Niche: {niche}
Topic: {topic}
Destination: {blog_url or '(blog post URL)'}

Generate the pin metadata + image prompt."""

    resp = c.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[{"role": "system", "content": PROMPT}, {"role": "user", "content": user}],
        max_tokens=600, temperature=0.6,
        response_format={"type": "json_object"},
    )
    text = (resp.choices[0].message.content or "").strip()
    if text.startswith("```"):
        text = text.strip("`").lstrip("json").strip()
    data = json.loads(text)
    return PinSet(
        title=str(data.get("title", ""))[:100],
        description=str(data.get("description", ""))[:500],
        alt_text=str(data.get("alt_text", ""))[:500],
        board_suggestion=str(data.get("board_suggestion", "")),
        image_prompt=str(data.get("image_prompt", "")),
        aspect_ratio=str(data.get("aspect_ratio", "2:3")),
    )
