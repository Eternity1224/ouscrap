def classify_document(text: str, categories: list) -> str:
    text_lower = (text or "").lower()
    for cat in categories:
        if cat.lower() in text_lower:
            return cat
    return "Non classifie"
