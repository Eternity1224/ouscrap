import Icon from './Icon';

/** Etat vide avec message et action optionnelle. */
export default function EmptyState({ title = 'Aucun résultat', message, action, icon = 'inbox' }) {
  return (
    <div className="empty-state">
      <div className="empty-state__icon" aria-hidden="true">
        <Icon name={icon} />
      </div>
      <h3 className="empty-state__title">{title}</h3>
      {message && <p className="empty-state__message">{message}</p>}
      {action && <div className="empty-state__action">{action}</div>}
    </div>
  );
}
