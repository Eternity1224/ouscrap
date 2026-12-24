import Icon from '../common/Icon';
import { formatNumber } from '../../utils/formatNumber';

/** Carte statistique du tableau de bord (sans ruban, avec icone). */
export default function StatCard({ label, value, hint, tone = 'neutral', icon = 'analytics' }) {
  return (
    <article className={`stat-card stat-card--${tone}`}>
      <div className="stat-card__head">
        <p className="stat-card__label">{label}</p>
        <span className="stat-card__icon" aria-hidden="true">
          <Icon name={icon} />
        </span>
      </div>
      <p className="stat-card__value">{formatNumber(value)}</p>
      {hint && <p className="stat-card__hint">{hint}</p>}
    </article>
  );
}
