from app.scrapers.html.base_html import BaseHTMLScraper


class J360Scraper(BaseHTMLScraper):
    NAME = "j360"
    ENABLED_BY_DEFAULT = False
    LIST_URL = "https://www.j360.info/appels-d-offres/?act=securite-informatique"

    def fetch(self):
        # Le site est protege par un anti-bot (Cloudflare-like, statut 202,
        # "Making sure you're not a bot!"). Aucune annonces n'est accessible
        # sans contournement de protection, ce qui est hors perimetre.
        raise RuntimeError(
            "j360.info bloque l'acces via un anti-bot (statut 202, 'Making sure you're not a bot!'). "
            "Aucune annonce extraite. Contournement de protection interdit."
        )
