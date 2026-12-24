import re
from concurrent.futures import ThreadPoolExecutor

import httpx
from bs4 import BeautifulSoup

from app.config import settings
from app.scrapers.date_utils import parse_date
from app.scrapers.html.base_html import BaseHTMLScraper

_HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}


class WuriPayScraper(BaseHTMLScraper):
    NAME = "wuripay"
    BASE_URL = "https://wuripay.com"
    LIST_URL = "https://wuripay.com/marches-publics/benin/it"
    MAX_WORKERS = 8

    def fetch(self):
        results = []
        r = httpx.get(self.LIST_URL, timeout=20, follow_redirects=True, headers=_HEADERS)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")

        links = []
        seen = set()
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if not href.startswith("/marches-publics/benin/ao/"):
                continue
            if href in seen:
                continue
            seen.add(href)
            links.append({"url": self.BASE_URL + href, "title": a.get_text(" ", strip=True)})

        if not links:
            return results

        with ThreadPoolExecutor(max_workers=min(self.MAX_WORKERS, len(links))) as pool:
            contents = list(pool.map(lambda item: self._fetch_detail(item["url"]), links))

        for item, content in zip(links, contents):
            publication_date, deadline = self._extract_dates(content)
            results.append({
                "title": item["title"] or "Marche public Benin IT",
                "original_url": item["url"],
                "source": self.NAME,
                "content": content,
                "category": "Marche public / IT",
                "publication_date": publication_date,
                "deadline": deadline,
            })
        return results

    @staticmethod
    def _extract_dates(text):
        """Les dates sont affichees lorsqu'elles sont publiques (sinon 'Visible apres inscription')."""
        publication_date = None
        deadline = None
        if not text:
            return publication_date, deadline
        match = re.search(r"Date (?:de cl[ôo]ture|limite)\s*(?:le)?\s*:?\s*(\d{2}/\d{2}/\d{4})", text, re.I)
        if match:
            deadline = parse_date(match.group(1))
        match = re.search(r"(?:Publi[ée]e?|Publication)\s+le\s*:?\s*(\d{2}/\d{2}/\d{4})", text, re.I)
        if match:
            publication_date = parse_date(match.group(1))
        return publication_date, deadline

    def _fetch_detail(self, url):
        try:
            r = httpx.get(url, timeout=15, follow_redirects=True, headers=_HEADERS)
            r.raise_for_status()
            soup = BeautifulSoup(r.text, "html.parser")
            text = soup.get_text(" ", strip=True)
            return text[: settings.MAX_CONTENT_LENGTH]
        except Exception:
            return ""
