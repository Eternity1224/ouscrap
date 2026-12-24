import Icon from '../common/Icon';
import { formatNumber } from '../../utils/formatNumber';

/** Répartition des documents par catégorie (barres CSS, sans librairie externe). */
export default function CategoryChart({ data = {} }) {
  const entries = Object.entries(data)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 5);
  const total = entries.reduce((sum, [, count]) => sum + count, 0);
  const max = Math.max(1, ...entries.map(([, count]) => count));

  return (
    <section className="card dashboard-card chart-card" aria-labelledby="category-chart-title">
      <div className="dashboard-panel__head">
        <div>
          <h2 id="category-chart-title" className="dashboard-panel__title">Catégories</h2>
          <p className="dashboard-panel__subtitle">Top {entries.length || 'des'} catégories</p>
        </div>
        <Icon name="category" className="dashboard-panel__icon" />
      </div>
      {entries.length === 0 ? (
        <p className="muted">Aucune donnée.</p>
      ) : (
        <ul className="chart">
          {entries.map(([category, count]) => (
            <li key={category} className="chart__row">
              <span className="chart__label" title={category}>{category}</span>
              <span className="chart__track">
                <span className="chart__bar" style={{ width: `${(count / max) * 100}%` }} />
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
