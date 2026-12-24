import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import Breadcrumbs from '../components/layout/Breadcrumbs';
import PageHeader from '../components/layout/PageHeader';
import Loading from '../components/common/Loading';
import EmptyState from '../components/common/EmptyState';
import DocumentCard from '../components/documents/DocumentCard';
import { apiFetch } from '../services/api';
import { useUpdateDocument, useDeleteDocument } from '../hooks/useDocuments';
import { useToast } from '../store/uiStore';
import { decodeHtml } from '../utils/decodeHtml';

/** Documents archives. */
export default function Archives() {
  const addToast = useToast();
  const [busyId, setBusyId] = useState(null);
  const { data: documents = [], isLoading } = useQuery({
    queryKey: ['archives'],
    queryFn: () => apiFetch('/archives/?limit=200'),
  });
  const updateDocument = useUpdateDocument();
  const deleteDocument = useDeleteDocument();

  const toggle = async (doc, field) => {
    setBusyId(doc.id);
    try {
      await updateDocument.mutateAsync({ id: doc.id, payload: { [field]: !doc[field] } });
      addToast('Document mis à jour', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    } finally {
      setBusyId(null);
    }
  };

  const handleDelete = async (doc) => {
    if (!window.confirm(`Supprimer "${decodeHtml(doc.title)}" ?`)) return;
    try {
      await deleteDocument.mutateAsync(doc.id);
      addToast('Document supprimé', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  return (
    <>
      <Breadcrumbs items={[{ label: 'Archives' }]} />
      <PageHeader title="Archives" subtitle="Documents archivés, conservés hors de la liste principale." />
      {isLoading ? (
        <Loading />
      ) : documents.length === 0 ? (
        <EmptyState title="Aucun document archivé" message="Archivez des documents pour les retrouver ici." icon="archive" />
      ) : (
        <div className="cards-grid">
          {documents.map((doc) => (
            <DocumentCard
              key={doc.id}
              document={doc}
              onToggleFavorite={(d) => toggle(d, 'favorite')}
              onToggleArchive={(d) => toggle(d, 'archived')}
              onDelete={handleDelete}
              busy={busyId === doc.id}
            />
          ))}
        </div>
      )}
    </>
  );
}
