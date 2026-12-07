"""Scrape Hacker News headlines or sample quotes into a text or JSON file."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import requests
from bs4 import BeautifulSoup


SOURCES = {
    "tech": "https://news.ycombinator.com/",
    "quotes": "https://quotes.toscrape.com/",
}


def scrape_items(source: str, limit: int, session: Any = requests) -> list[dict[str, str]]:
    """Fetch and extract headline or quote records from a supported source."""
    response = session.get(SOURCES[source], timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    items: list[dict[str, str]] = []

    if source == "tech":
        for link in soup.select(".titleline > a")[:limit]:
            items.append(
                {
                    "title": link.get_text(" ", strip=True),
                    "url": str(link.get("href", "")),
                }
            )
    else:
        for quote in soup.select(".quote")[:limit]:
            text = quote.select_one(".text")
            author = quote.select_one(".author")
            if text and author:
                items.append(
                    {
                        "quote": text.get_text(" ", strip=True).strip("“”\""),
                        "author": author.get_text(" ", strip=True),
                    }
                )

    if not items:
        raise ValueError(f"No {source} items were found; the page structure may have changed.")
    return items


def format_items(items: list[dict[str, str]], source: str, output_format: str) -> str:
    if output_format == "json":
        return json.dumps(items, ensure_ascii=False, indent=2) + "\n"

    if source == "tech":
        return "\n".join(
            f"{index}. {item['title']}\n   {item['url']}"
            for index, item in enumerate(items, start=1)
        ) + "\n"
    return "\n\n".join(
        f"“{item['quote']}”\n— {item['author']}" for item in items
    ) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="tech")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--output", type=Path, help="Output file path")
    args = parser.parse_args()

    if args.limit < 1:
        parser.error("--limit must be at least 1")

    try:
        items = scrape_items(args.source, args.limit)
        content = format_items(items, args.source, args.format)
        output = args.output or Path(
            "scraped_items.json" if args.format == "json" else "scraped_items.txt"
        )
        output.write_text(content, encoding="utf-8")
    except (requests.RequestException, OSError, ValueError) as error:
        print(f"Scraping failed: {error}", file=sys.stderr)
        return 1

    print(f"Saved {len(items)} {args.source} items to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
