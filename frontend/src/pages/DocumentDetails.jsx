import { useEffect, useRef, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import Breadcrumbs from '../components/layout/Breadcrumbs';
import PageHeader from '../components/layout/PageHeader';
import Button from '../components/common/Button';
import Loading from '../components/common/Loading';
import EmptyState from '../components/common/EmptyState';
import DocumentPreview from '../components/documents/DocumentPreview';
import DocumentNoteModal from '../components/modals/DocumentNoteModal';
import { useDocumentQuery, useUpdateDocument, useDeleteDocument } from '../hooks/useDocuments';
import { useToast } from '../store/uiStore';
import { decodeHtml } from '../utils/decodeHtml';

/** Fiche détaillée d'un document : contenu, flags et notes. */
export default function DocumentDetails() {
  const { id } = useParams();
  const navigate = useNavigate();
  const addToast = useToast();
  const { data: doc, isLoading, isError, error } = useDocumentQuery(id);
  const updateDocument = useUpdateDocument();
  const deleteDocument = useDeleteDocument();
  const [notesOpen, setNotesOpen] = useState(false);
  const autoMarkedId = useRef(null);

  // Marque le document comme lu a la premiere ouverture (sans ecraser un
  // "Marquer non lu" explicite effectue ensuite par l'utilisateur).
  useEffect(() => {
    if (!doc || doc.read_status || autoMarkedId.current === doc.id) return;
    autoMarkedId.current = doc.id;
    updateDocument.mutate({ id: Number(id), payload: { read_status: true } });
  }, [doc, id, updateDocument]);

  const toggle = async (field) => {
    try {
      await updateDocument.mutateAsync({ id: Number(id), payload: { [field]: !doc[field] } });
      addToast('Document mis à jour', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  const handleDelete = async () => {
    if (!window.confirm('Supprimer définitivement ce document ?')) return;
    try {
      await deleteDocument.mutateAsync(Number(id));
      addToast('Document supprimé', 'success');
      navigate('/documents', { replace: true });
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  if (isLoading) return <Loading />;
  if (isError || !doc) {
    return (
      <EmptyState
        title="Document introuvable"
        message={error?.message || "Ce document n'existe pas ou ne vous appartient pas."}
        icon="warning"
        action={<Link className="btn btn--primary btn--md" to="/documents">Retour aux documents</Link>}
      />
    );
  }

  return (
    <>
      <Breadcrumbs items={[{ label: 'Documents', to: '/documents' }, { label: decodeHtml(doc.title) }]} />
      <PageHeader
        title="Détail du document"
        actions={
          <>
            <Button variant="secondary" onClick={() => toggle('read_status')}>
              {doc.read_status ? 'Marquer non lu' : 'Marquer lu'}
            </Button>
            <Button variant="secondary" onClick={() => toggle('favorite')}>
              {doc.favorite ? 'Retirer des favoris' : 'Ajouter aux favoris'}
            </Button>
            <Button variant="secondary" onClick={() => toggle('archived')}>
              {doc.archived ? 'Désarchiver' : 'Archiver'}
            </Button>
            <Button variant="secondary" onClick={() => setNotesOpen(true)}>Notes</Button>
            <Button variant="danger" onClick={handleDelete} loading={deleteDocument.isPending}>Supprimer</Button>
          </>
        }
      />
      <DocumentPreview document={doc} />
      <DocumentNoteModal open={notesOpen} onClose={() => setNotesOpen(false)} documentId={Number(id)} />
    </>
  );
}
