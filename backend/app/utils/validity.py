"""Statut de validite d'une offre (calcule a partir de sa date limite)."""
from datetime import datetime, timedelta, timezone

EXPIRING_DAYS = 7

VALIDITY_UNKNOWN = "unknown"
VALIDITY_EXPIRED = "expired"
VALIDITY_EXPIRING = "expiring"
VALIDITY_VALID = "valid"


def _as_naive_utc(value):
    """Ramene une datetime a un naif UTC (les dates stockees sont naives UTC)."""
    if value is None:
        return None
    if value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


def validity_status(deadline, now=None) -> str:
    """Retourne unknown, expired, expiring (<= 7 jours) ou valid."""
    deadline = _as_naive_utc(deadline)
    if deadline is None:
        return VALIDITY_UNKNOWN
    current = _as_naive_utc(now) or datetime.now(timezone.utc).replace(tzinfo=None)
    if deadline < current:
        return VALIDITY_EXPIRED
    if deadline - current <= timedelta(days=EXPIRING_DAYS):
        return VALIDITY_EXPIRING
    return VALIDITY_VALID
