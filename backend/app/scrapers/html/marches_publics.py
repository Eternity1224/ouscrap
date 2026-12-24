import re
from concurrent.futures import ThreadPoolExecutor

import httpx
from bs4 import BeautifulSoup

from app.config import settings
from app.scrapers.date_utils import parse_date
from app.scrapers.html.base_html import BaseHTMLScraper

_HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}


class MarchesPublicsScraper(BaseHTMLScraper):
    NAME = "marches-publics"
    BASE_URL = "https://marches-publics.com"
    LIST_URL = "https://marches-publics.com/theme/cybersecurite"
    MAX_WORKERS = 4

    def fetch(self):
        results = []
        r = httpx.get(self.LIST_URL, timeout=20, follow_redirects=True, headers=_HEADERS)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")

        links = []
        seen = set()
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if not href.startswith("/appel-offre/"):
                continue
            if "#dce" in href:
                continue
            if href in seen:
                continue
            seen.add(href)

            title = a.get_text(" ", strip=True) or "Appel d'offres cybersecurite"
            url = self.BASE_URL + href
            card_text = self._card_text(a)
            publication_date, deadline = self._extract_dates(card_text)
            links.append({
                "title": title,
                "url": url,
                "publication_date": publication_date,
                "deadline": deadline,
            })

        if not links:
            return results

        with ThreadPoolExecutor(max_workers=min(self.MAX_WORKERS, len(links))) as pool:
            details = list(pool.map(lambda item: self._fetch_detail(item["url"]), links))

        for item, (content, detail_pub, detail_deadline) in zip(links, details):
            results.append({
                "title": item["title"],
                "original_url": item["url"],
                "source": self.NAME,
                "content": content or item["title"],
                "category": "Marche public / Cybersecurite",
                "publication_date": item["publication_date"] or detail_pub,
                "deadline": item["deadline"] or detail_deadline,
            })
        return results

    @staticmethod
    def _card_text(anchor):
        """Remonte jusqu'a la carte de l'offre qui contient publication et cloture."""
        node = anchor
        for _ in range(8):
            node = node.parent
            if node is None:
                break
            text = node.get_text(" ", strip=True)
            if "Publié le" in text and "Clôture" in text:
                return text
        return ""

    @staticmethod
    def _extract_dates(text):
        publication_date = None
        deadline = None
        if not text:
            return publication_date, deadline
        match = re.search(r"Publi[ée]\s+le\s+(\d{2}/\d{2}/\d{4})", text, re.I)
        if match:
            publication_date = parse_date(match.group(1))
        match = re.search(r"Cl[ôo]ture\s*:?\s*(\d{2}/\d{2}/\d{4})", text, re.I)
        if not match:
            match = re.search(r"Date limite de r[ée]ception des offres\s*:\s*(\d{2}/\d{2}/\d{4})", text, re.I)
        if match:
            deadline = parse_date(match.group(1))
        return publication_date, deadline

    @classmethod
    def _extract_content(cls, soup: BeautifulSoup) -> str:
        """Extrait le contenu detaille de l'avis en paragraphes lisibles."""
        container = (
            soup.select_one(".content")
            or soup.select_one("article")
            or soup.select_one("main")
            or soup.body
        )
        if container is None:
            return ""
        for tag in container.find_all(["script", "style", "nav", "form", "button", "footer", "header", "aside"]):
            tag.decompose()
        raw_lines = container.get_text("\n", strip=True).splitlines()
        lines = [re.sub(r"\s+", " ", line).strip() for line in raw_lines]
        lines = [line for line in lines if line]
        paragraphs = []
        current = []
        for line in lines:
            current.append(line)
            joined = " ".join(current)
            if len(joined) >= 400 or (
                len(joined) >= 120 and line.endswith((".", "!", "?", ":"))
            ):
                paragraphs.append(joined)
                current = []
        if current:
            paragraphs.append(" ".join(current))
        text = "\n\n".join(paragraphs)
        return text[: settings.MAX_CONTENT_LENGTH]

    @classmethod
    def _fetch_detail(cls, url):
        try:
            r = httpx.get(url, timeout=20, follow_redirects=True, headers=_HEADERS)
            r.raise_for_status()
            soup = BeautifulSoup(r.text, "html.parser")
            content = cls._extract_content(soup)
            publication_date, deadline = cls._extract_dates(soup.get_text(" ", strip=True)[:20000])
            return content, publication_date, deadline
        except Exception:
            return "", None, None

    @classmethod
    def fetch_detail_dates(cls, url):
        """Lit les dates sur la page detail (utilise pour rattraper les anciens documents)."""
        r = httpx.get(url, timeout=25, follow_redirects=True, headers=_HEADERS)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        return cls._extract_dates(soup.get_text(" ", strip=True)[:20000])

    @classmethod
    def fetch_detail_content(cls, url):
        """Lit le contenu detaille d'un avis (utilise pour enrichir les anciens documents)."""
        r = httpx.get(url, timeout=25, follow_redirects=True, headers=_HEADERS)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        return cls._extract_content(soup)
