import Icon from '../common/Icon';
import { Link } from 'react-router-dom';
import { formatNumber } from '../../utils/formatNumber';

const VALIDITY_META = [
  { key: 'valid', label: 'Valides', color: 'var(--color-success)', dotClass: 'valid' },
  { key: 'expiring', label: 'Expirent bientôt', color: 'var(--color-warning)', dotClass: 'expiring' },
  { key: 'expired', label: 'Expirées', color: 'var(--color-danger)', dotClass: 'expired' },
  { key: 'unknown', label: 'Sans date limite', color: 'rgb(148 163 184 / 80%)', dotClass: 'unknown' },
];

/** Repartition des offres par validite (anneau CSS + legende). */
export default function ValidityChart({ data = {} }) {
  const entries = VALIDITY_META.map((meta) => ({ ...meta, count: data[meta.key] || 0 }));
  const total = entries.reduce((sum, entry) => sum + entry.count, 0);

  let cursor = 0;
  const segments = entries
    .filter((entry) => entry.count > 0)
    .map((entry) => {
      const start = cursor;
      cursor += (entry.count / total) * 100;
      return `${entry.color} ${start}% ${cursor}%`;
    });
  const ringBackground = total
    ? `conic-gradient(${segments.join(', ')})`
    : 'conic-gradient(rgb(148 163 184 / 35%) 0 100%)';

  return (
    <section className="card dashboard-card chart-card" aria-labelledby="validity-chart-title">
      <div className="dashboard-panel__head">
        <div>
          <h2 id="validity-chart-title" className="dashboard-panel__title">Validité des offres</h2>
          <p className="dashboard-panel__subtitle">Répartition par date limite</p>
        </div>
        <Link className="dashboard-panel__link" to="/documents">
          Détails <Icon name="chevron_right" />
        </Link>
      </div>

      {total === 0 ? (
        <p className="muted">Aucune offre pour le moment.</p>
      ) : (
        <div className="validity-card__body">
          <div
            className="validity-donut"
            role="img"
            aria-label={`${formatNumber(total)} offres : ${entries
              .map((entry) => `${entry.label} ${entry.count}`)
              .join(', ')}`}
          >
            <div className="validity-donut__ring" style={{ background: ringBackground }}>
              <div className="validity-donut__center">
                <span className="validity-donut__total">{formatNumber(total)}</span>
                <span className="validity-donut__unit">offres</span>
              </div>
            </div>
          </div>
          <ul className="validity-legend">
            {entries.map((entry) => (
              <li key={entry.key} className="validity-legend__item">
                <span className="validity-legend__label">
                  <span className={`validity-legend__dot validity-legend__dot--${entry.dotClass}`} aria-hidden="true" />
                  {entry.label}
                </span>
                <span className="validity-legend__value">
                  {formatNumber(entry.count)}
                  <span className="validity-legend__pct">
                    {total ? ` · ${Math.round((entry.count / total) * 100)} %` : ''}
                  </span>
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}
