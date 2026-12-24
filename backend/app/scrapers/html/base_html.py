from app.scrapers.base import BaseScraper


class BaseHTMLScraper(BaseScraper):
    NAME = None
    LIST_URL = None

    def name(self):
        return self.NAME
