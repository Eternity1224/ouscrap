import re

import httpx
from bs4 import BeautifulSoup

from app.config import settings
from app.scrapers.date_utils import parse_date
from app.scrapers.html.base_html import BaseHTMLScraper


class BceaOScraper(BaseHTMLScraper):
    NAME = "bceao"
    BASE_URL = "https://www.bceao.int"
    LIST_URL = "https://www.bceao.int/en/appels_offres"

    def fetch(self):
        results = []
        r = httpx.get(self.LIST_URL, timeout=20, follow_redirects=True,
                      headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"})
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")

        seen = set()
        for a in soup.find_all("a", href=True):
            raw_href = a["href"]
            if raw_href.startswith("/en/appels-offres/"):
                url = self.BASE_URL + raw_href
            elif raw_href.startswith("https://www.bceao.int/en/appels-offres/"):
                url = raw_href
            else:
                continue
            if url.rstrip("/") == self.LIST_URL.rstrip("/"):
                continue
            if url in seen:
                continue

            item = a.find_parent(class_="itemDoc") or a
            title_el = item.select_one(".ttr")
            title = (title_el.get_text(" ", strip=True) if title_el else "") or a.get_text(" ", strip=True)
            title = title or "Appel d'offres BCEAO"

            pub_el = item.select_one(".infoFile time")
            deadline_el = item.select_one(".subTtr time")
            publication_date = self._time_value(pub_el)
            deadline = self._time_value(deadline_el)
            if publication_date is None or deadline is None:
                fallback_pub, fallback_deadline = self._extract_dates(item.get_text(" ", strip=True))
                publication_date = publication_date or fallback_pub
                deadline = deadline or fallback_deadline

            seen.add(url)
            content = self._fetch_detail(url)
            results.append({
                "title": title,
                "original_url": url,
                "source": self.NAME,
                "content": content,
                "category": "Appel d'offres / Institutionnel",
                "publication_date": publication_date,
                "deadline": deadline,
            })
        return results

    @staticmethod
    def _time_value(time_el):
        if time_el is None:
            return None
        return parse_date(time_el.get("datetime") or time_el.get_text(" ", strip=True))

    @staticmethod
    def _extract_dates(text):
        publication_date = None
        deadline = None
        match = re.search(r"Publi[ée]\s+le\s+(\d{1,2}\s+\w+\s+\d{4}|\d{2}/\d{2}/\d{4})", text or "", re.I)
        if match:
            publication_date = parse_date(match.group(1))
        match = re.search(r"Date limite\s+le\s+(\d{1,2}\s+\w+\s+\d{4}|\d{2}/\d{2}/\d{4})", text or "", re.I)
        if match:
            deadline = parse_date(match.group(1))
        return publication_date, deadline

    def _fetch_detail(self, url):
        try:
            r = httpx.get(url, timeout=15, follow_redirects=True,
                          headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"})
            r.raise_for_status()
            soup = BeautifulSoup(r.text, "html.parser")
            text = soup.get_text(" ", strip=True)
            return text[: settings.MAX_CONTENT_LENGTH]
        except Exception:
            return ""
