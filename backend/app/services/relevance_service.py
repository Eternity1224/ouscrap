import html
import unicodedata


def _normalize(value: str | None) -> str:
    return html.unescape(value or "").strip()


def _fold(value: str | None) -> str:
    """Minuscules sans accents pour comparer les mots-cles et le texte."""
    normalized = unicodedata.normalize("NFD", _normalize(value).lower())
    return "".join(char for char in normalized if unicodedata.category(char) != "Mn")


def _term_of(keyword) -> str:
    return _normalize(getattr(keyword, "term", keyword))


def _terms(keywords) -> list[str]:
    return [term for term in (_term_of(kw) for kw in keywords or []) if term]


def matched_keywords(text: str, keywords) -> list[str]:
    """Retourne les mots-cles presents dans le texte (comparaison insensible a la casse et aux entites HTML)."""
    haystack = _fold(text)
    if not haystack:
        return []
    return [term for term in _terms(keywords) if _fold(term) in haystack]


def compute_relevance(text: str, keywords) -> float:
    """Part des mots-cles actifs presents dans le texte, entre 0 et 1."""
    terms = _terms(keywords)
    if not text or not terms:
        return 0.0
    hits = matched_keywords(text, keywords)
    return round(len(hits) / len(terms), 2)


def get_scoring_keywords(db, user_id: int | None):
    """Mots-cles actifs et non exclus d'un utilisateur (ou tous si user_id est None)."""
    from app.models.keyword import Keyword

    query = db.query(Keyword).filter(Keyword.active.is_(True))
    if user_id is not None:
        query = query.filter(Keyword.user_id == user_id)
    return [kw for kw in query.all() if not kw.excluded and kw.term]


def apply_relevance(document, keywords) -> None:
    """Met a jour le score de pertinence et les mots-cles detectes d'un document."""
    text = f"{document.title or ''} {document.content or ''}"
    hits = matched_keywords(text, keywords)
    terms = _terms(keywords)
    document.relevance_score = round(len(hits) / len(terms), 2) if terms else 0.0
    document.keywords_detected = ", ".join(hits) or None


def recompute_user_documents(db, user_id: int | None) -> int:
    """Recalcule la pertinence de tous les documents d'un utilisateur (apres changement de mots-cles)."""
    from app.models.document import Document

    keywords = get_scoring_keywords(db, user_id)
    query = db.query(Document)
    if user_id is not None:
        query = query.filter(Document.user_id == user_id)
    documents = query.all()
    for document in documents:
        apply_relevance(document, keywords)
    db.commit()
    return len(documents)
