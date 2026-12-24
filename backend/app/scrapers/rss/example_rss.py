from app.scrapers.base import BaseScraper

class ExampleRSSScraper(BaseScraper):
    def fetch(self):
        return [{"title": "Exemple RSS", "original_url": "https://example.com", "source": "example", "content": ""}]
