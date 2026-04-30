"""pinterest-factory CLI."""

from __future__ import annotations

import csv
from pathlib import Path

import click

from .generate import pin_metadata


@click.group()
def cli() -> None:
    """Pinterest pin factory."""


@cli.command()
@click.option("--niche", required=True, help="e.g. 'easy-weeknight-dinners'")
@click.option("--topics-file", type=click.Path(exists=True, path_type=Path), required=True,
               help="One topic per line")
@click.option("--blog-domain", help="If set, append /<topic-slug> as the destination link")
@click.option("--out", type=click.Path(path_type=Path), required=True)
def batch(niche: str, topics_file: Path, blog_domain: str | None, out: Path) -> None:
    """Generate metadata + image prompts for many pins; write CSV."""
    topics = [t.strip() for t in topics_file.read_text(encoding="utf-8").splitlines() if t.strip()]
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=[
            "topic", "title", "description", "alt_text", "board_suggestion",
            "image_prompt", "aspect_ratio", "destination_url",
        ])
        w.writeheader()
        for t in topics:
            try:
                p = pin_metadata(niche=niche, topic=t, blog_url=blog_domain)
            except Exception as e:
                click.echo(f"  ERROR {t}: {e}", err=True)
                continue
            slug = t.lower().replace(" ", "-")
            url = f"{blog_domain}/{slug}" if blog_domain else ""
            w.writerow({
                "topic": t, "title": p.title, "description": p.description,
                "alt_text": p.alt_text, "board_suggestion": p.board_suggestion,
                "image_prompt": p.image_prompt, "aspect_ratio": p.aspect_ratio,
                "destination_url": url,
            })
    click.echo(f"wrote {len(topics)} pins to {out}")


if __name__ == "__main__":
    cli()
