import Badge from '../common/Badge';
import { decodeHtml } from '../../utils/decodeHtml';
import { formatDate, formatDateShort } from '../../utils/formatDate';
import { getValidity } from '../../utils/validity';
import ValidityBadge from './ValidityBadge';

/** Aperçu détaillé d'un document (contenu affiche en texte brut, jamais en HTML). */
export default function DocumentPreview({ document }) {
  if (!document) return null;

  const title = decodeHtml(document.title) || '';
  const content = decodeHtml(document.content) || '';
  const hasDistinctContent = Boolean(content.trim()) && content.trim() !== title.trim();
  const validity = getValidity(document.deadline);
  const paragraphs = hasDistinctContent
    ? content.split(/\n+/).map((part) => part.trim()).filter(Boolean)
    : [];

  return (
    <article className="card doc-preview">
      <header className="doc-preview__header">
        <div>
          <h2 className="doc-preview__title">{title}</h2>
          <div className="doc-preview__meta">
            <Badge>{document.source}</Badge>
            <ValidityBadge deadline={document.deadline} />
          </div>
        </div>
        <div className="doc-preview__flags">
          {document.favorite && <Badge tone="warning">Favori</Badge>}
          {document.archived && <Badge>Archivé</Badge>}
        </div>
      </header>

      <dl className="doc-preview__details">
        <div><dt>URL d'origine</dt><dd><a href={document.original_url} target="_blank" rel="noreferrer noopener">{document.original_url}</a></dd></div>
        <div><dt>Date de publication</dt><dd>{document.publication_date ? formatDateShort(document.publication_date) : 'Non communiquée'}</dd></div>
        <div><dt>Date limite</dt><dd>{document.deadline ? formatDateShort(document.deadline) : 'Non communiquée'}</dd></div>
        <div><dt>Validité</dt><dd>{validity.label} · {validity.remaining}</dd></div>
        <div><dt>Région</dt><dd>{document.region || 'Non précisée'}</dd></div>
        <div><dt>Date de collecte</dt><dd>{formatDate(document.collection_date)}</dd></div>
        <div><dt>Pertinence</dt><dd>{Math.round((document.relevance_score || 0) * 100)} %</dd></div>
        <div><dt>Mots-clés détectés</dt><dd>{decodeHtml(document.keywords_detected) || 'Aucun'}</dd></div>
        <div><dt>Langue</dt><dd>{document.language || 'Non renseignée'}</dd></div>
      </dl>

      {document.summary && (
        <section className="doc-preview__section">
          <h3>Résumé</h3>
          <p className="doc-preview__summary">{decodeHtml(document.summary)}</p>
        </section>
      )}

      <section className="doc-preview__section">
        <div className="doc-preview__section-head">
          <h3>Contenu</h3>
          {document.original_url && (
            <a className="btn btn--secondary btn--sm" href={document.original_url} target="_blank" rel="noreferrer noopener">
              Ouvrir l'offre
            </a>
          )}
        </div>
        {hasDistinctContent ? (
          <div className="doc-preview__content">
            {paragraphs.map((paragraph, index) => (
              <p key={index}>{paragraph}</p>
            ))}
          </div>
        ) : (
          <div className="doc-preview__content doc-preview__content--empty">
            <p>Aucune description détaillée n'a été récupérée pour cette offre.</p>
            {document.original_url && (
              <p>
                <a href={document.original_url} target="_blank" rel="noreferrer noopener">Consulter l'annonce sur le site source</a>
              </p>
            )}
          </div>
        )}
      </section>
    </article>
  );
}
