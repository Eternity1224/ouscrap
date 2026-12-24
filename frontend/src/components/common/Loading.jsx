/** Indicateur de chargement accessible. */
export default function Loading({ label = 'Chargement...' }) {
  return (
    <div className="loading" role="status" aria-live="polite">
      <span className="loading__spinner" aria-hidden="true" />
      <span>{label}</span>
    </div>
  );
}
