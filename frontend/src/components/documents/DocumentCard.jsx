import { Link } from 'react-router-dom';
import Badge from '../common/Badge';
import DocumentActions from './DocumentActions';
import { decodeHtml } from '../../utils/decodeHtml';
import { formatDateShort } from '../../utils/formatDate';
import ValidityBadge from './ValidityBadge';

/** Carte document (mobile / grille). */
export default function DocumentCard({ document, onToggleFavorite, onToggleArchive, onDelete, busy = false }) {
  return (
    <article className="card doc-card">
      <header className="doc-card__header">
        <h3 className="doc-card__title">
          <Link to={`/documents/${document.id}`} title={decodeHtml(document.title)}>
            {decodeHtml(document.title)}
          </Link>
        </h3>
        <Badge>{document.source}</Badge>
      </header>
      <ValidityBadge deadline={document.deadline} />
      <p className="doc-card__meta">
        {document.region ? `${document.region} · ` : ''}{formatDateShort(document.collection_date)} ·{' '}
        {Math.round((document.relevance_score || 0) * 100)} %
      </p>
      {document.summary && <p className="doc-card__summary">{decodeHtml(document.summary)}</p>}
      <footer className="doc-card__footer">
        <Link className="btn btn--ghost btn--sm" to={`/documents/${document.id}`}>Voir</Link>
        <DocumentActions
          document={document}
          onToggleFavorite={onToggleFavorite}
          onToggleArchive={onToggleArchive}
          onDelete={onDelete}
          busy={busy}
        />
      </footer>
    </article>
  );
}
