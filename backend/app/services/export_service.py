import csv
import json
from io import StringIO

_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def _csv_safe(value) -> str:
    text = "" if value is None else str(value)
    if text.startswith(_FORMULA_PREFIXES):
        return "'" + text
    return text


def export_csv(documents: list) -> str:
    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "title", "source", "category", "url"])
    for d in documents:
        writer.writerow([
            d.id,
            _csv_safe(d.title),
            _csv_safe(d.source),
            _csv_safe(d.category),
            _csv_safe(d.original_url),
        ])
    return buf.getvalue()


def export_json(documents: list) -> str:
    data = [
        {
            "id": d.id,
            "title": d.title,
            "source": d.source,
            "category": d.category,
            "url": d.original_url,
        }
        for d in documents
    ]
    return json.dumps(data, ensure_ascii=False, indent=2)
