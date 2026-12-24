import html
import re


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def escape_html(text: str) -> str:
    """Echappe &, < et > (idempotent) sans transformer les apostrophes/guillemets du texte."""
    return html.escape(html.unescape(text or ""), quote=False)


def clean_scraped_text(text: str) -> str:
    """Nettoie un texte (entites HTML, tiret cadratin) puis l'echappe pour un stockage sur."""
    cleaned = html.unescape(text or "").replace("\u2014", "-")
    return escape_html(cleaned)
