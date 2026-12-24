import { useEffect, useMemo, useState } from 'react';
import Breadcrumbs from '../components/layout/Breadcrumbs';
import PageHeader from '../components/layout/PageHeader';
import Button from '../components/common/Button';
import Icon from '../components/common/Icon';
import Loading from '../components/common/Loading';
import EmptyState from '../components/common/EmptyState';
import DocumentSearch from '../components/documents/DocumentSearch';
import DocumentFilters from '../components/documents/DocumentFilters';
import DocumentTable from '../components/documents/DocumentTable';
import DocumentCard from '../components/documents/DocumentCard';
import DocumentFormModal from '../components/documents/DocumentFormModal';
import CategoryModal from '../components/modals/CategoryModal';
import KeywordModal from '../components/modals/KeywordModal';
import ExportModal from '../components/modals/ExportModal';
import { useDebounce } from '../hooks/useDebounce';
import { useDocumentsQuery, useUpdateDocument, useDeleteDocument } from '../hooks/useDocuments';
import { useToast } from '../store/uiStore';
import { decodeHtml } from '../utils/decodeHtml';

const PAGE_LIMIT = 10;

/** Liste des documents : recherche, filtres, pagination et actions. */
export default function Documents() {
  const addToast = useToast();
  const [q, setQ] = useState('');
  const debouncedQ = useDebounce(q, 300);
  const [filters, setFilters] = useState({ favorite: '', archived: 'false' });
  const [page, setPage] = useState(0);
  const [view, setView] = useState('table');
  const [busyId, setBusyId] = useState(null);
  const [modal, setModal] = useState(null); // 'create' | 'catégories' | 'keywords' | 'export'

  const params = useMemo(
    () => ({ q: debouncedQ, ...filters, skip: page * PAGE_LIMIT, limit: PAGE_LIMIT }),
    [debouncedQ, filters, page],
  );
  const { data, isLoading, isError, error } = useDocumentsQuery(params);
  const updateDocument = useUpdateDocument();
  const deleteDocument = useDeleteDocument();

  useEffect(() => {
    setPage(0);
  }, [debouncedQ, filters]);

  const documents = data?.items || [];
  const total = data?.total || 0;
  const totalPages = Math.max(1, Math.ceil(total / PAGE_LIMIT));

  const toggleFlag = async (doc, field) => {
    setBusyId(doc.id);
    try {
      await updateDocument.mutateAsync({ id: doc.id, payload: { [field]: !doc[field] } });
      addToast(field === 'favorite' ? 'Favori mis à jour' : 'Archivage mis à jour', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    } finally {
      setBusyId(null);
    }
  };

  const handleDelete = async (doc) => {
    if (!window.confirm(`Supprimer le document "${decodeHtml(doc.title)}" ?`)) return;
    setBusyId(doc.id);
    try {
      await deleteDocument.mutateAsync(doc.id);
      addToast('Document supprimé', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    } finally {
      setBusyId(null);
    }
  };

  return (
    <>
      <Breadcrumbs items={[{ label: 'Documents' }]} />
      <PageHeader
        title="Documents"
        subtitle={`${total} document(s) dans votre veille.`}
        actions={
          <>
            <Button onClick={() => setModal('create')}>Nouveau document</Button>
            <Button variant="secondary" onClick={() => setModal('categories')}>Catégories</Button>
            <Button variant="secondary" onClick={() => setModal('keywords')}>Mots-clés</Button>
            <Button variant="secondary" onClick={() => setModal('export')}>Exporter</Button>
          </>
        }
      />

      <section className="card filters-card" aria-label="Recherche et filtres">
        <div className="filters-bar">
          <DocumentSearch value={q} onChange={setQ} />
          <DocumentFilters filters={filters} onChange={setFilters} />
        </div>
        <div className="filters-bar__view" role="group" aria-label="Affichage">
          <Button variant={view === 'table' ? 'primary' : 'ghost'} size="sm" onClick={() => setView('table')}>Tableau</Button>
          <Button variant={view === 'cards' ? 'primary' : 'ghost'} size="sm" onClick={() => setView('cards')}>Cartes</Button>
        </div>
      </section>

      {isLoading ? (
        <Loading />
      ) : isError ? (
        <EmptyState title="Erreur de chargement" message={error?.message} icon="warning" />
      ) : documents.length === 0 ? (
        <EmptyState
          title="Aucun document"
          message="Lancez une collecte depuis la page Collectes ou créez un document manuellement."
          action={<Button onClick={() => setModal('create')}>Nouveau document</Button>}
        />
      ) : view === 'table' ? (
        <DocumentTable
          documents={documents}
          onToggleFavorite={(doc) => toggleFlag(doc, 'favorite')}
          onToggleArchive={(doc) => toggleFlag(doc, 'archived')}
          onDelete={handleDelete}
          busyId={busyId}
        />
      ) : (
        <div className="cards-grid">
          {documents.map((doc) => (
            <DocumentCard
              key={doc.id}
              document={doc}
              onToggleFavorite={(d) => toggleFlag(d, 'favorite')}
              onToggleArchive={(d) => toggleFlag(d, 'archived')}
              onDelete={handleDelete}
              busy={busyId === doc.id}
            />
          ))}
        </div>
      )}

      {total > PAGE_LIMIT && (
        <nav className="pagination" aria-label="Pagination">
          <Button variant="secondary" size="sm" disabled={page === 0} onClick={() => setPage((p) => Math.max(0, p - 1))}>
            <Icon name="chevron_left" /> Précédent
          </Button>
          <span className="pagination__info">Page {page + 1} / {totalPages}</span>
          <Button variant="secondary" size="sm" disabled={page + 1 >= totalPages} onClick={() => setPage((p) => p + 1)}>
            Suivant <Icon name="chevron_right" />
          </Button>
        </nav>
      )}

      <DocumentFormModal open={modal === 'create'} onClose={() => setModal(null)} />
      <CategoryModal open={modal === 'categories'} onClose={() => setModal(null)} />
      <KeywordModal open={modal === 'keywords'} onClose={() => setModal(null)} />
      <ExportModal open={modal === 'export'} onClose={() => setModal(null)} />
    </>
  );
}
