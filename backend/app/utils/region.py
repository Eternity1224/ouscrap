"""Extraction de la region geographique d'une offre depuis son URL source."""
from urllib.parse import urlparse

REGION_LABELS = {
    "auvergne-rhone-alpes": "Auvergne-Rhône-Alpes",
    "bourgogne-franche-comte": "Bourgogne-Franche-Comté",
    "bretagne": "Bretagne",
    "centre-val-de-loire": "Centre-Val de Loire",
    "corse": "Corse",
    "grand-est": "Grand Est",
    "hauts-de-france": "Hauts-de-France",
    "ile-de-france": "Île-de-France",
    "normandie": "Normandie",
    "nouvelle-aquitaine": "Nouvelle-Aquitaine",
    "occitanie": "Occitanie",
    "pays-de-la-loire": "Pays de la Loire",
    "provence-alpes-cote-dazur": "Provence-Alpes-Côte d'Azur",
    "guadeloupe": "Guadeloupe",
    "martinique": "Martinique",
    "guyane": "Guyane",
    "la-reunion": "La Réunion",
    "mayotte": "Mayotte",
}

COUNTRY_LABELS = {
    "benin": "Bénin",
    "burkina-faso": "Burkina Faso",
    "cote-divoire": "Côte d'Ivoire",
    "mali": "Mali",
    "niger": "Niger",
    "senegal": "Sénégal",
    "togo": "Togo",
    "guinee": "Guinée",
    "cameroun": "Cameroun",
}


def _slug_label(slug: str) -> str:
    return slug.replace("-", " ").replace("'", "'").strip().capitalize()


def extract_region(url: str, source: str | None = None) -> str | None:
    """Deduit une region lisible de l'URL (marches-publics, wuripay, free-work, bceao)."""
    if not url:
        return None
    parsed = urlparse(url)
    host = (parsed.netloc or "").lower()
    path = parsed.path or ""
    parts = [part for part in path.split("/") if part]

    if "marches-publics.com" in host:
        if "appel-offre" in parts:
            index = parts.index("appel-offre")
            tail = parts[index + 1:]
            if tail:
                slug = tail[0].lower()
                if slug == "outre-mer" and len(tail) > 1:
                    dept = tail[1].lower()
                    return REGION_LABELS.get(dept, _slug_label(dept))
                return REGION_LABELS.get(slug, _slug_label(slug))

    if "wuripay.com" in host and "marches-publics" in parts:
        index = parts.index("marches-publics")
        tail = parts[index + 1:]
        if tail:
            slug = tail[0].lower()
            if slug not in ("ao", "appel-offre"):
                return COUNTRY_LABELS.get(slug, _slug_label(slug))

    if "bceao.int" in host:
        return "Afrique de l'Ouest"

    if "free-work.com" in host:
        return "France"

    if source == "marches-publics":
        return None
    if source == "wuripay":
        return None
    return None
