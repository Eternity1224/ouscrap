import Badge from '../common/Badge';
import { COLLECTION_STATUS_LABELS, COLLECTION_STATUS_TONES } from '../../utils/constants';
import { formatDate } from '../../utils/formatDate';

/** Historique tabulaire des collectes. */
export default function CollectionHistory({ collections, onSelect }) {
  return (
    <div className="table-wrap">
      <table className="table">
        <caption className="visually-hidden">Historique des collectes</caption>
        <thead>
          <tr>
            <th scope="col">Collecte</th>
            <th scope="col">Statut</th>
            <th scope="col">Nouveaux</th>
            <th scope="col">Date</th>
            <th scope="col"><span className="visually-hidden">Détails</span></th>
          </tr>
        </thead>
        <tbody>
          {collections.map((col) => (
            <tr key={col.id}>
              <td data-label="Collecte">#{col.id}</td>
              <td data-label="Statut">
                <Badge tone={COLLECTION_STATUS_TONES[col.status] || 'neutral'}>
                  {COLLECTION_STATUS_LABELS[col.status] || col.status}
                </Badge>
              </td>
              <td data-label="Nouveaux">{col.results_count ?? 0}</td>
              <td data-label="Date">{formatDate(col.created_at)}</td>
              <td data-label="Détails">
                <button type="button" className="btn btn--ghost btn--sm" onClick={() => onSelect?.(col)}>
                  Résultats
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
