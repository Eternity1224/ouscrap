import { useState } from 'react';
import Modal from '../common/Modal';
import Button from '../common/Button';
import Loading from '../common/Loading';
import EmptyState from '../common/EmptyState';
import { useDocumentNotes } from '../../hooks/useDocuments';
import { useToast } from '../../store/uiStore';
import { formatDate } from '../../utils/formatDate';
import { decodeHtml } from '../../utils/decodeHtml';

/** Notes personnelles attachées à un document. */
export default function DocumentNoteModal({ open, onClose, documentId }) {
  const { notesQuery, createNote, deleteNote } = useDocumentNotes(documentId);
  const addToast = useToast();
  const [content, setContent] = useState('');

  const handleAdd = async (event) => {
    event.preventDefault();
    if (!content.trim()) return;
    try {
      await createNote.mutateAsync(content.trim());
      setContent('');
      addToast('Note ajoutée', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  const handleDelete = async (noteId) => {
    try {
      await deleteNote.mutateAsync(noteId);
      addToast('Note supprimée', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  const notes = notesQuery.data || [];

  return (
    <Modal open={open} title="Notes du document" onClose={onClose} size="lg">
      <form className="form-stack" onSubmit={handleAdd}>
        <label className="field__label" htmlFor="note-content">Nouvelle note</label>
        <textarea
          id="note-content"
          className="input textarea"
          rows={3}
          value={content}
          onChange={(e) => setContent(e.target.value)}
          maxLength={2000}
          placeholder="Votre commentaire..."
        />
        <div>
          <Button type="submit" loading={createNote.isPending} disabled={!content.trim()}>Ajouter la note</Button>
        </div>
      </form>

      {notesQuery.isLoading ? (
        <Loading />
      ) : notes.length === 0 ? (
        <EmptyState title="Aucune note" message="Ajoutez une note pour garder une trace de votre analyse." />
      ) : (
        <ul className="list">
          {notes.map((note) => (
            <li key={note.id} className="list__item list__item--stack">
              <p className="note-content">{decodeHtml(note.content)}</p>
              <span className="list__actions">
                <span className="muted">{formatDate(note.created_at)}</span>
                <Button variant="ghost" size="sm" onClick={() => handleDelete(note.id)}>Supprimer</Button>
              </span>
            </li>
          ))}
        </ul>
      )}
    </Modal>
  );
}
