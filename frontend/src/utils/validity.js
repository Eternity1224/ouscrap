/** Calcule la validite d'une offre et le temps restant avant sa date limite. */
const EXPIRING_DAYS = 7;
const DAY_MS = 24 * 60 * 60 * 1000;

function formatDuration(ms) {
  const minutes = Math.max(1, Math.floor(ms / 60000));
  if (minutes < 60) return `${minutes} min`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours} h`;
  const days = Math.floor(hours / 24);
  if (days < 60) return `${days} j`;
  const months = Math.floor(days / 30);
  if (months < 12) return `${months} mois`;
  const years = Math.floor(days / 365);
  return `${years} an${years > 1 ? 's' : ''}`;
}

export function getValidity(deadline, now = Date.now()) {
  if (!deadline) {
    return {
      status: 'unknown',
      label: 'Sans date limite',
      tone: 'neutral',
      remaining: 'Date limite non communiquée',
    };
  }
  const date = new Date(deadline);
  if (Number.isNaN(date.getTime())) {
    return {
      status: 'unknown',
      label: 'Sans date limite',
      tone: 'neutral',
      remaining: 'Date limite non communiquée',
    };
  }
  const diff = date.getTime() - now;
  if (diff < 0) {
    return {
      status: 'expired',
      label: 'Expirée',
      tone: 'danger',
      remaining: `Expirée depuis ${formatDuration(-diff)}`,
    };
  }
  const remaining = `Se termine dans ${formatDuration(diff)}`;
  if (diff <= EXPIRING_DAYS * DAY_MS) {
    return { status: 'expiring', label: 'Expire bientôt', tone: 'warning', remaining };
  }
  return { status: 'valid', label: 'Valide', tone: 'success', remaining };
}
