from app.scrapers.html.free_work import FreeWorkScraper
from app.scrapers.html.wuripay import WuriPayScraper
from app.scrapers.html.bceao import BceaOScraper
from app.scrapers.html.j360 import J360Scraper
from app.scrapers.html.marches_publics import MarchesPublicsScraper

REGISTRY = {
    "free-work": FreeWorkScraper,
    "wuripay": WuriPayScraper,
    "bceao": BceaOScraper,
    "j360": J360Scraper,
    "marches-publics": MarchesPublicsScraper,
}


def register(name: str, scraper):
    REGISTRY[name] = scraper


def get(name: str):
    return REGISTRY.get(name)
