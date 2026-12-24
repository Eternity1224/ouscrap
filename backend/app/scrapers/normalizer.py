from app.scrapers.date_utils import parse_date
from app.utils.text_cleaner import clean_scraped_text
from app.utils.region import extract_region


def normalize_document(raw: dict) -> dict:
    """Normalise la sortie d'un scraper (accepte `url` ou `original_url`)."""
    url = raw.get("original_url") or raw.get("url") or ""
    return {
        "title": clean_scraped_text(raw.get("title", "")),
        "original_url": url,
        "source": raw.get("source", ""),
        "content": clean_scraped_text(raw.get("content", "")),
        "category": raw.get("category", ""),
        "region": raw.get("region") or extract_region(url, raw.get("source", "")),
        "publication_date": parse_date(raw.get("publication_date")),
        "deadline": parse_date(raw.get("deadline")),
    }
