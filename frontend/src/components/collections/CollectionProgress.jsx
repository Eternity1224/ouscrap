import Badge from '../common/Badge';
import Loading from '../common/Loading';
import { COLLECTION_STATUS_LABELS, COLLECTION_STATUS_TONES } from '../../utils/constants';

/** Bandeau de progression/statut d'une collecte. */
export default function CollectionProgress({ collection }) {
  if (!collection) return null;
  const running = collection.status === 'running' || collection.status === 'pending';
  return (
    <div className="collection-progress card">
      {running ? (
        <Loading label="Collecte en cours..." />
      ) : (
        <Badge tone={COLLECTION_STATUS_TONES[collection.status] || 'neutral'}>
          {COLLECTION_STATUS_LABELS[collection.status] || collection.status}
        </Badge>
      )}
      <span className="collection-progress__count">
        {collection.results_count ?? 0} nouveau(x) document(s)
      </span>
    </div>
  );
}
