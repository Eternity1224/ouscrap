from app.scrapers.base import BaseScraper

class ExampleAPIScraper(BaseScraper):
    def fetch(self):
        return [{"title": "Exemple API", "original_url": "https://example.com", "source": "example", "content": ""}]
