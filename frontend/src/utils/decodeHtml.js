/**
 * Decode les entites HTML (&#x27;, &amp;, &quot;...) pour un affichage texte.
 * Le backend stocke volontairement les textes echappes ; React les rendant
 * comme noeuds texte, on restitue ici les caracteres d'origine sans injecter
 * de HTML (pas de dangerouslySetInnerHTML).
 */
export function decodeHtml(value) {
  if (value === null || value === undefined) return value;
  if (typeof value !== 'string') return value;
  let text = value;
  if (text.includes('&')) {
    const doc = new DOMParser().parseFromString(text, 'text/html');
    text = doc.documentElement.textContent ?? text;
  }
  // Jamais de tiret cadratin dans l'interface.
  return text.replace(/\u2014/g, '-');
}
