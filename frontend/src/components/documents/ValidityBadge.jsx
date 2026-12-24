import Badge from '../common/Badge';
import { getValidity } from '../../utils/validity';
import { formatDateShort } from '../../utils/formatDate';

/** Affiche le statut de validite d'une offre et son temps restant. */
export default function ValidityBadge({ deadline }) {
  const validity = getValidity(deadline);
  const exact = deadline ? `Date limite : ${formatDateShort(deadline)}` : 'Aucune date limite';

  return (
    <span className={`validity validity--${validity.status}`} title={exact}>
      <Badge tone={validity.tone}>{validity.label}</Badge>
      <span className="validity__remaining">{validity.remaining}</span>
    </span>
  );
}
