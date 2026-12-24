import { useState } from 'react';
import { Link } from 'react-router-dom';
import Breadcrumbs from '../components/layout/Breadcrumbs';
import PageHeader from '../components/layout/PageHeader';
import Loading from '../components/common/Loading';
import EmptyState from '../components/common/EmptyState';
import Badge from '../components/common/Badge';
import Button from '../components/common/Button';
import CategoryModal from '../components/modals/CategoryModal';
import KeywordModal from '../components/modals/KeywordModal';
import CollectionControls from '../components/collections/CollectionControls';
import CollectionProgress from '../components/collections/CollectionProgress';
import CollectionCard from '../components/collections/CollectionCard';
import CollectionHistory from '../components/collections/CollectionHistory';
import { useCollectionsQuery, useCollectionResults, useRunCollection, useDeleteCollection } from '../hooks/useCollections';
import { useSourcesQuery } from '../hooks/useSources';
import { useToast } from '../store/uiStore';
import { formatDateShort } from '../utils/formatDate';
import { decodeHtml } from '../utils/decodeHtml';

const RESULT_TONES = { new: 'success', duplicate: 'neutral', error: 'danger' };

/** Page des collectes : lancement, historique et résultats. */
export default function Collections() {
  const addToast = useToast();
  const [selected, setSelected] = useState(null);
  const [modal, setModal] = useState(null);
  const { data: collections = [], isLoading } = useCollectionsQuery({ limit: 200 });
  const { data: sources = [] } = useSourcesQuery({ only_active: true, limit: 200 });
  const { data: results = [], isLoading: resultsLoading } = useCollectionResults(selected?.id);
  const runCollection = useRunCollection();
  const deleteCollection = useDeleteCollection();

  const handleRun = async (chosenSources) => {
    try {
      const created = await runCollection.mutateAsync(chosenSources);
      setSelected(created);
      addToast(`Collecte terminée : ${created.results_count} nouveau(x) document(s)`, 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  const handleDelete = async (collection) => {
    if (!window.confirm('Supprimer cette collecte et ses résultats ?')) return;
    try {
      await deleteCollection.mutateAsync(collection.id);
      if (selected?.id === collection.id) setSelected(null);
      addToast('Collecte supprimée', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  return (
    <>
      <Breadcrumbs items={[{ label: 'Collectes' }]} />
      <PageHeader
        title="Collectes"
        subtitle="Lancez et suivez vos collectes de documents."
        actions={
          <>
            <Button variant="secondary" onClick={() => setModal('categories')}>Catégories</Button>
            <Button variant="secondary" onClick={() => setModal('keywords')}>Mots-clés</Button>
          </>
        }
      />

      <div className="stack">
        <CollectionControls sources={sources} onRun={handleRun} running={runCollection.isPending} />

        {selected && (
          <section className="stack" aria-label="Collecte sélectionnée">
            <CollectionProgress collection={selected} />
            <CollectionCard
              collection={selected}
              onDelete={handleDelete}
              selected
            />
            <div className="card">
              <h2 className="card__title">Résultats de la collecte #{selected.id}</h2>
              {resultsLoading ? (
                <Loading />
              ) : results.length === 0 ? (
                <p className="muted">Aucun résultat détaillé pour cette collecte.</p>
              ) : (
                <div className="table-wrap">
                  <table className="table">
                    <caption className="visually-hidden">Résultats de la collecte</caption>
                    <thead>
                      <tr>
                        <th scope="col">Titre</th>
                        <th scope="col">Source</th>
                        <th scope="col">Statut</th>
                        <th scope="col">URL</th>
                      </tr>
                    </thead>
                    <tbody>
                      {results.map((res) => (
                        <tr key={res.id}>
                          <td data-label="Titre">
                            {res.document_id ? (
                              <Link className="table__link" to={`/documents/${res.document_id}`}>{decodeHtml(res.title)}</Link>
                            ) : (
                              decodeHtml(res.title)
                            )}
                          </td>
                          <td data-label="Source"><Badge>{res.source}</Badge></td>
                          <td data-label="Statut"><Badge tone={RESULT_TONES[res.status] || 'neutral'}>{res.status}</Badge></td>
                          <td data-label="URL" className="table__truncate">
                            {res.url ? <a href={res.url} target="_blank" rel="noreferrer noopener">{res.url}</a> : 'Non renseignée'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </section>
        )}

        <section className="stack" aria-label="Historique des collectes">
          <h2 className="section-title">Historique</h2>
          {isLoading ? (
            <Loading />
          ) : collections.length === 0 ? (
            <EmptyState
              title="Aucune collecte"
              message="Cochez vos sources et lancez votre première collecte."
              icon="sync"
            />
          ) : (
            <CollectionHistory collections={collections} onSelect={setSelected} />
          )}
          <p className="muted">Dernière mise à jour : {formatDateShort(new Date().toISOString())}</p>
        </section>
      </div>
      <CategoryModal open={modal === 'categories'} onClose={() => setModal(null)} />
      <KeywordModal open={modal === 'keywords'} onClose={() => setModal(null)} />
    </>
  );
}
