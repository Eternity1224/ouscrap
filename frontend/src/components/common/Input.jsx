import { useId } from 'react';

/** Champ texte accessible avec label, aide et message d'erreur. */
export default function Input({ label, error, hint, id, className = '', ...rest }) {
  const generatedId = useId();
  const inputId = id || generatedId;
  return (
    <div className={`field ${className}`.trim()}>
      {label && <label className="field__label" htmlFor={inputId}>{label}</label>}
      <input
        id={inputId}
        className={`input ${error ? 'input--error' : ''}`.trim()}
        aria-invalid={error ? 'true' : undefined}
        aria-describedby={error ? `${inputId}-error` : undefined}
        {...rest}
      />
      {hint && !error && <p className="field__hint">{hint}</p>}
      {error && <p className="field__error" id={`${inputId}-error`}>{error}</p>}
    </div>
  );
}
