/** Formate un nombre avec separateur de milliers francais. */
export function formatNumber(value) {
  const n = Number(value ?? 0);
  if (Number.isNaN(n)) return '0';
  return new Intl.NumberFormat('fr-FR').format(n);
}
