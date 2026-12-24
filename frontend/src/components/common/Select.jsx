import { useId } from 'react';

/** Liste deroulante accessible. */
export default function Select({ label, children, id, error, className = '', ...rest }) {
  const generatedId = useId();
  const selectId = id || generatedId;
  return (
    <div className={`field ${className}`.trim()}>
      {label && <label className="field__label" htmlFor={selectId}>{label}</label>}
      <select id={selectId} className={`input select ${error ? 'input--error' : ''}`.trim()} {...rest}>
        {children}
      </select>
      {error && <p className="field__error">{error}</p>}
    </div>
  );
}
