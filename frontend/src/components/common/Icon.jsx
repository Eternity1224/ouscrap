/** Icone Google Fonts Material Symbols (Rounded). */
export default function Icon({ name, filled = false, className = '' }) {
  const classes = ['material-symbols-rounded', 'icon', filled ? 'icon--filled' : '', className]
    .filter(Boolean)
    .join(' ');
  return (
    <span className={classes} aria-hidden="true">
      {name}
    </span>
  );
}
