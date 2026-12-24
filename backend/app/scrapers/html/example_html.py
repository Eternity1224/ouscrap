from app.scrapers.base import BaseScraper

class ExampleHTMLScraper(BaseScraper):
    def fetch(self):
        return [{"title": "Exemple HTML", "url": "https://example.com", "source": "example", "content": ""}]
