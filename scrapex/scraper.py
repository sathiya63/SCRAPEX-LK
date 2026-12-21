"""Responsible scraper for the public Books to Scrape training website."""
from __future__ import annotations

import re
import time
from datetime import datetime, timezone
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
RATING_MAP = {
    "One": "1 star",
    "Two": "2 stars",
    "Three": "3 stars",
    "Four": "4 stars",
    "Five": "5 stars",
}
HEADERS = {
    "User-Agent": "SCRAPEX-LK-EducationalBot/1.0 (+https://github.com/sathiya63/SCRAPEX-LK)"
}


class ScrapeError(RuntimeError):
    """Raised when the training website cannot be scraped."""


def parse_price(value: str) -> float:
    # Extract the numeric amount even if the currency symbol is decoded oddly
    # (for example, "Â£51.77" instead of "£51.77").
    cleaned = value.replace(",", "")
    match = re.search(r"-?\d+(?:\.\d+)?", cleaned)
    if not match:
        raise ValueError(f"Could not find a numeric price in: {value!r}")
    return float(match.group())


def parse_book_card(card, page_url: str, scraped_at: str | None = None) -> dict:
    title_link = card.select_one("h3 a")
    price_tag = card.select_one(".price_color")
    stock_tag = card.select_one(".availability")
    rating_tag = card.select_one("p.star-rating")
    if not title_link or not price_tag:
        raise ValueError("Book card is missing a title or price.")

    rating_class = next(
        (name for name in rating_tag.get("class", []) if name in RATING_MAP),
        "Unknown",
    ) if rating_tag else "Unknown"

    return {
        "title": title_link.get("title") or title_link.get_text(strip=True),
        "price": parse_price(price_tag.get_text(strip=True)),
        "rating": RATING_MAP.get(rating_class, "Unknown"),
        "stock": " ".join(stock_tag.get_text(" ", strip=True).split())
        if stock_tag else "Unknown",
        "category": "Books",
        "url": urljoin(page_url, title_link.get("href", "")),
        "scraped_at": scraped_at or datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def scrape_books(max_pages: int = 2, delay_seconds: float = 0.4) -> list[dict]:
    """Collect book cards from the site's public catalogue pages.

    The page limit and small delay keep this demo intentionally lightweight.
    This function does not attempt to bypass access controls or anti-bot systems.
    """
    if not 1 <= max_pages <= 5:
        raise ValueError("max_pages must be between 1 and 5.")

    session = requests.Session()
    session.headers.update(HEADERS)
    results: list[dict] = []
    page_url = BASE_URL
    skipped_cards = 0
    first_parse_error: str | None = None

    for page_number in range(max_pages):
        try:
            response = session.get(page_url, timeout=20)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise ScrapeError(f"Could not retrieve catalogue page {page_number + 1}: {exc}") from exc

        if not response.encoding or response.encoding.lower() == "iso-8859-1":
            response.encoding = response.apparent_encoding or "utf-8"

        soup = BeautifulSoup(response.text, "html.parser")
        cards = soup.select("article.product_pod")
        if not cards:
            if page_number == 0:
                raise ScrapeError(
                    "The page loaded, but no book cards were detected. "
                    "The training website's page structure may have changed."
                )
            break

        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        for card in cards:
            try:
                results.append(parse_book_card(card, page_url, timestamp))
            except (TypeError, ValueError) as exc:
                skipped_cards += 1
                if first_parse_error is None:
                    first_parse_error = str(exc)

        next_link = soup.select_one("li.next a")
        if not next_link:
            break
        page_url = urljoin(page_url, next_link.get("href", ""))
        if page_number < max_pages - 1 and delay_seconds > 0:
            time.sleep(delay_seconds)

    if not results:
        detail = f" First parsing error: {first_parse_error}" if first_parse_error else ""
        raise ScrapeError(
            f"Found product cards but could not extract any records "
            f"({skipped_cards} cards skipped).{detail}"
        )

    return results
