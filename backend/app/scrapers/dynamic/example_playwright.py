from app.scrapers.base import BaseScraper

class ExamplePlaywrightScraper(BaseScraper):
    def fetch(self):
        return [{"title": "Exemple Playwright", "original_url": "https://example.com", "source": "example", "content": ""}]
