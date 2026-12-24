import { useState } from 'react';
import Modal from '../common/Modal';
import Button from '../common/Button';
import Input from '../common/Input';
import Loading from '../common/Loading';
import EmptyState from '../common/EmptyState';
import { useCategoriesQuery, useCategoryMutations } from '../../hooks/useCategories';
import { useToast } from '../../store/uiStore';

/** Gestion des catégories : ajout, modification et suppression. */
export default function CategoryModal({ open, onClose }) {
  const { data: categories = [], isLoading } = useCategoriesQuery();
  const { createCategory, updateCategory, deleteCategory } = useCategoryMutations();
  const addToast = useToast();
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [editingId, setEditingId] = useState(null);

  const busy = createCategory.isPending || updateCategory.isPending;

  const resetForm = () => {
    setName('');
    setDescription('');
    setEditingId(null);
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!name.trim()) return;
    const payload = { name: name.trim(), description: description.trim() || null };
    try {
      if (editingId) {
        await updateCategory.mutateAsync({ id: editingId, payload });
        addToast('Catégorie mise à jour', 'success');
      } else {
        await createCategory.mutateAsync(payload);
        addToast('Catégorie ajoutée', 'success');
      }
      resetForm();
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  const startEdit = (cat) => {
    setEditingId(cat.id);
    setName(cat.name || '');
    setDescription(cat.description || '');
  };

  const handleDelete = async (cat) => {
    if (!window.confirm(`Supprimer la catégorie "${cat.name}" ?`)) return;
    try {
      await deleteCategory.mutateAsync(cat.id);
      if (editingId === cat.id) resetForm();
      addToast('Catégorie supprimée', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  return (
    <Modal open={open} title="Catégories" onClose={onClose} size="lg">
      <form className="form-inline" onSubmit={handleSubmit}>
        <Input label="Nom" value={name} onChange={(e) => setName(e.target.value)} required maxLength={100} />
        <Input label="Description" value={description} onChange={(e) => setDescription(e.target.value)} maxLength={500} />
        <Button type="submit" loading={busy}>{editingId ? 'Enregistrer' : 'Ajouter'}</Button>
        {editingId && (
          <Button variant="ghost" onClick={resetForm}>Annuler</Button>
        )}
      </form>
      {isLoading ? (
        <Loading />
      ) : categories.length === 0 ? (
        <EmptyState title="Aucune catégorie" message="Ajoutez une catégorie pour classifier vos documents." />
      ) : (
        <ul className="list">
          {categories.map((cat) => (
            <li key={cat.id} className="list__item">
              <span>
                <strong>{cat.name}</strong>
                {cat.description && <span className="muted"> : {cat.description}</span>}
              </span>
              <span className="list__actions">
                <Button variant="secondary" size="sm" onClick={() => startEdit(cat)}>Modifier</Button>
                <Button variant="ghost" size="sm" onClick={() => handleDelete(cat)}>Supprimer</Button>
              </span>
            </li>
          ))}
        </ul>
      )}
    </Modal>
  );
}
