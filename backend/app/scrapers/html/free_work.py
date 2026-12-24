import re
from concurrent.futures import ThreadPoolExecutor

import httpx
from bs4 import BeautifulSoup

from app.config import settings
from app.scrapers.date_utils import parse_date
from app.scrapers.html.base_html import BaseHTMLScraper

_HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}


class FreeWorkScraper(BaseHTMLScraper):
    NAME = "free-work"
    BASE_URL = "https://www.free-work.com"
    LIST_URL = "https://www.free-work.com/fr/tech-it/jobs/pentesting"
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
            if not href.startswith("/fr/tech-it/job-mission/"):
                continue
            if href in seen:
                continue
            title = a.get_text(" ", strip=True)
            if not title or title == "Voir cette offre":
                continue
            seen.add(href)
            links.append({
                "title": title,
                "url": self.BASE_URL + href,
                "publication_date": self._list_publication_date(a),
            })

        if not links:
            return results

        with ThreadPoolExecutor(max_workers=min(self.MAX_WORKERS, len(links))) as pool:
            contents = list(pool.map(lambda item: self._fetch_detail(item["url"]), links))

        for item, content in zip(links, contents):
            publication_date = item["publication_date"]
            if publication_date is None and content:
                match = re.search(r"Publi[ée]e?\s+le\s+(\d{2}/\d{2}/\d{4})", content)
                if match:
                    publication_date = parse_date(match.group(1))
            results.append({
                "title": item["title"],
                "original_url": item["url"],
                "source": self.NAME,
                "content": content,
                "category": "Pentesting / Cybersecurite",
                "publication_date": publication_date,
                # free-work n'affiche pas de date limite sur ses missions.
                "deadline": None,
            })
        return results

    @staticmethod
    def _list_publication_date(anchor):
        """La carte de resultat expose la date de publication dans un <time>."""
        node = anchor
        for _ in range(5):
            node = node.parent
            if node is None:
                break
            time_el = node.find("time")
            if time_el is not None:
                return parse_date(time_el.get("datetime") or time_el.get_text(" ", strip=True))
        return None

    def _fetch_detail(self, url):
        try:
            r = httpx.get(url, timeout=15, follow_redirects=True, headers=_HEADERS)
            r.raise_for_status()
            soup = BeautifulSoup(r.text, "html.parser")
            text = soup.get_text(" ", strip=True)
            return text[: settings.MAX_CONTENT_LENGTH]
        except Exception:
            return ""
