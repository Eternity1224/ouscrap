/** Infobulle legere basee sur l'attribut title + texte accessible. */
export default function Tooltip({ text, children }) {
  return (
    <span className="tooltip" title={text} data-tooltip={text}>
      {children}
    </span>
  );
}
