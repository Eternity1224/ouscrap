import { Link } from 'react-router-dom';
import Badge from '../common/Badge';
import Icon from '../common/Icon';
import { decodeHtml } from '../../utils/decodeHtml';
import { formatDateShort } from '../../utils/formatDate';
import ValidityBadge from '../documents/ValidityBadge';

/** Derniers documents collectés, présentés en grille compacte. */
export default function RecentDocuments({ documents = [] }) {
  return (
    <section className="card dashboard-card recent-card" aria-labelledby="recent-docs-title">
      <div className="dashboard-panel__head">
        <div>
          <h2 id="recent-docs-title" className="dashboard-panel__title">Derniers documents</h2>
          <p className="dashboard-panel__subtitle">Les ajouts les plus récents à votre veille</p>
        </div>
        <Link className="dashboard-panel__link" to="/documents">
          Tout voir <Icon name="chevron_right" />
        </Link>
      </div>
      {documents.length === 0 ? (
        <p className="muted">Aucun document récent.</p>
      ) : (
        <ul className="recent-grid">
          {documents.map((doc) => (
            <li key={doc.id} className="recent-item">
              <div className="recent-item__top">
                <Link className="recent-item__title" to={`/documents/${doc.id}`} title={decodeHtml(doc.title)}>
                  {decodeHtml(doc.title)}
                </Link>
                <span className="recent-item__score" title="Pertinence">
                  {Math.round((doc.relevance_score || 0) * 100)} %
                </span>
              </div>
              <div className="recent-item__meta">
                <Badge>{doc.source}</Badge>
                <ValidityBadge deadline={doc.deadline} />
                {doc.region && (
                  <span className="recent-item__region">
                    <Icon name="location_on" /> {doc.region}
                  </span>
                )}
                <time className="recent-item__date" dateTime={doc.collection_date || undefined}>
                  {formatDateShort(doc.collection_date)}
                </time>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
