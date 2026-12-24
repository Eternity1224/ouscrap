import { Link } from 'react-router-dom';
import Badge from '../common/Badge';
import DocumentActions from './DocumentActions';
import { decodeHtml } from '../../utils/decodeHtml';
import { formatDateShort } from '../../utils/formatDate';
import ValidityBadge from './ValidityBadge';

function documentTitle(document) {
  return decodeHtml(document.title) || '';
}

/** Tableau de documents (desktop). */
export default function DocumentTable({ documents, onToggleFavorite, onToggleArchive, onDelete, busyId }) {
  return (
    <div className="table-wrap">
      <table className="table">
        <caption className="visually-hidden">Liste des documents</caption>
        <thead>
          <tr>
            <th scope="col">Titre</th>
            <th scope="col">Source</th>
            <th scope="col">Validité</th>
            <th scope="col">Pertinence</th>
            <th scope="col">Collecte</th>
            <th scope="col">Actions</th>
          </tr>
        </thead>
        <tbody>
          {documents.map((doc) => (
            <tr key={doc.id}>
              <td data-label="Titre">
                <Link className="table__link" to={`/documents/${doc.id}`} title={documentTitle(doc)}>
                  {documentTitle(doc)}
                </Link>
                {(doc.favorite || doc.archived) && (
                  <div className="table__tags">
                    {doc.favorite && <Badge tone="warning">Favori</Badge>}
                    {doc.archived && <Badge tone="neutral">Archivé</Badge>}
                  </div>
                )}
              </td>
              <td data-label="Source"><Badge>{doc.source}</Badge></td>
              <td data-label="Validité"><ValidityBadge deadline={doc.deadline} /></td>
              <td data-label="Pertinence">{Math.round((doc.relevance_score || 0) * 100)} %</td>
              <td data-label="Collecte">{formatDateShort(doc.collection_date)}</td>
              <td data-label="Actions">
                <DocumentActions
                  document={doc}
                  onToggleFavorite={onToggleFavorite}
                  onToggleArchive={onToggleArchive}
                  onDelete={onDelete}
                  busy={busyId === doc.id}
                />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
