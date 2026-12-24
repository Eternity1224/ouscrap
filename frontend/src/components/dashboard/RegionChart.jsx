import Icon from '../common/Icon';
import { formatNumber } from '../../utils/formatNumber';

/** Répartition des offres par région (top 6). */
export default function RegionChart({ data = {} }) {
  const entries = Object.entries(data)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 5);
  const total = entries.reduce((sum, [, count]) => sum + count, 0);
  const max = Math.max(1, ...entries.map(([, count]) => count));

  return (
    <section className="card dashboard-card chart-card" aria-labelledby="region-chart-title">
      <div className="dashboard-panel__head">
        <div>
          <h2 id="region-chart-title" className="dashboard-panel__title">Régions</h2>
          <p className="dashboard-panel__subtitle">Offres par zone géographique</p>
        </div>
        <Icon name="location_on" className="dashboard-panel__icon" />
      </div>
      {entries.length === 0 ? (
        <p className="muted">Aucune donnée.</p>
      ) : (
        <ul className="chart">
          {entries.map(([region, count]) => (
            <li key={region} className="chart__row">
              <span className="chart__label" title={region}>{region}</span>
              <span className="chart__track">
                <span className="chart__bar chart__bar--region" style={{ width: `${(count / max) * 100}%` }} />
              </span>
              <span className="chart__value">
                {formatNumber(count)}
                <small>{total ? `${Math.round((count / total) * 100)} %` : ''}</small>
              </span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
