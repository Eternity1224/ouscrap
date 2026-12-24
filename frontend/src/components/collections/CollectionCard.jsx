import Badge from '../common/Badge';
import Button from '../common/Button';
import { COLLECTION_STATUS_LABELS, COLLECTION_STATUS_TONES } from '../../utils/constants';
import { formatDate } from '../../utils/formatDate';

/** Carte resume d'une collecte. */
export default function CollectionCard({ collection, onDelete, selected = false }) {
  return (
    <article className={`card collection-card ${selected ? 'collection-card--selected' : ''}`.trim()}>
      <header className="collection-card__header">
        <h3 className="collection-card__title">Collecte #{collection.id}</h3>
        <Badge tone={COLLECTION_STATUS_TONES[collection.status] || 'neutral'}>
          {COLLECTION_STATUS_LABELS[collection.status] || collection.status}
        </Badge>
      </header>
      <dl className="collection-card__meta">
        <div><dt>Nouveaux documents</dt><dd>{collection.results_count ?? 0}</dd></div>
        <div><dt>Démarrée</dt><dd>{formatDate(collection.started_at)}</dd></div>
        <div><dt>Terminée</dt><dd>{formatDate(collection.finished_at)}</dd></div>
      </dl>
      <footer className="collection-card__footer">
        {onDelete && <Button variant="ghost" size="sm" onClick={() => onDelete(collection)}>Supprimer</Button>}
      </footer>
    </article>
  );
}
