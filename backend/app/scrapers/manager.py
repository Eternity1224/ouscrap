from app.scrapers.registry import REGISTRY

class ScraperManager:
    def run(self, name: str):
        scraper = REGISTRY.get(name)
        if not scraper:
            raise ValueError(f"Scraper {name} non enregistre")
        return scraper().fetch()
