import { useState } from 'react';
import Modal from '../common/Modal';
import Button from '../common/Button';
import Input from '../common/Input';
import Badge from '../common/Badge';
import Loading from '../common/Loading';
import EmptyState from '../common/EmptyState';
import { useKeywordsQuery, useKeywordMutations } from '../../hooks/useKeywords';
import { useCategoriesQuery } from '../../hooks/useCategories';
import { useToast } from '../../store/uiStore';

const EMPTY = { term: '', category: '', mandatory: false, excluded: false, active: true };

/** Gestion des mots-clés de veille (obligatoire / exclu / actif). */
export default function KeywordModal({ open, onClose }) {
  const { data: keywords = [], isLoading } = useKeywordsQuery();
  const { data: categories = [] } = useCategoriesQuery();
  const { createKeyword, updateKeyword, deleteKeyword } = useKeywordMutations();
  const addToast = useToast();
  const [form, setForm] = useState(EMPTY);
  const [editingId, setEditingId] = useState(null);

  const busy = createKeyword.isPending || updateKeyword.isPending;

  const resetForm = () => {
    setForm(EMPTY);
    setEditingId(null);
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!form.term.trim()) return;
    const payload = {
      term: form.term.trim(),
      category: form.category.trim() || null,
      mandatory: form.mandatory,
      excluded: form.excluded,
      active: form.active,
    };
    try {
      if (editingId) {
        await updateKeyword.mutateAsync({ id: editingId, payload });
        addToast('Mot-clé mis à jour', 'success');
      } else {
        await createKeyword.mutateAsync(payload);
        addToast('Mot-clé ajouté', 'success');
      }
      resetForm();
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  const startEdit = (kw) => {
    setEditingId(kw.id);
    setForm({
      term: kw.term || '',
      category: kw.category || '',
      mandatory: Boolean(kw.mandatory),
      excluded: Boolean(kw.excluded),
      active: Boolean(kw.active),
    });
  };

  const toggle = async (kw, field) => {
    try {
      await updateKeyword.mutateAsync({ id: kw.id, payload: { [field]: !kw[field] } });
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  const handleDelete = async (kw) => {
    if (!window.confirm(`Supprimer le mot-clé "${kw.term}" ?`)) return;
    try {
      await deleteKeyword.mutateAsync(kw.id);
      if (editingId === kw.id) resetForm();
      addToast('Mot-clé supprimé', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  return (
    <Modal open={open} title="Mots-clés" onClose={onClose} size="lg">
      <form className="form-stack" onSubmit={handleSubmit}>
        <div className="form-inline">
          <Input
            label="Terme"
            value={form.term}
            onChange={(e) => setForm((prev) => ({ ...prev, term: e.target.value }))}
            required
            maxLength={200}
            placeholder="ex: cybersécurité"
          />
          <Input
            label="Catégorie associée (optionnel)"
            list="keyword-categories"
            value={form.category}
            onChange={(e) => setForm((prev) => ({ ...prev, category: e.target.value }))}
            maxLength={100}
            placeholder="Choisir ou saisir une catégorie"
          />
          <datalist id="keyword-categories">
            {categories.map((cat) => (
              <option key={cat.id} value={cat.name} />
            ))}
          </datalist>
        </div>
        <div className="collection-controls__checks">
          <label className="checkbox">
            <input
              type="checkbox"
              checked={form.mandatory}
              onChange={(e) => setForm((prev) => ({ ...prev, mandatory: e.target.checked }))}
            />
            <span>Obligatoire</span>
          </label>
          <label className="checkbox">
            <input
              type="checkbox"
              checked={form.excluded}
              onChange={(e) => setForm((prev) => ({ ...prev, excluded: e.target.checked }))}
            />
            <span>Exclu (ignoré dans le scoring)</span>
          </label>
          <label className="checkbox">
            <input
              type="checkbox"
              checked={form.active}
              onChange={(e) => setForm((prev) => ({ ...prev, active: e.target.checked }))}
            />
            <span>Actif</span>
          </label>
        </div>
        <div className="modal-actions">
          <Button type="submit" loading={busy} disabled={!form.term.trim()}>
            {editingId ? 'Enregistrer' : 'Ajouter'}
          </Button>
          {editingId && (
            <Button variant="ghost" onClick={resetForm}>Annuler</Button>
          )}
        </div>
      </form>
      {isLoading ? (
        <Loading />
      ) : keywords.length === 0 ? (
        <EmptyState title="Aucun mot-clé" message="Ajoutez des mots-clés pour scorer la pertinence des documents." />
      ) : (
        <ul className="list">
          {keywords.map((kw) => (
            <li key={kw.id} className="list__item">
              <span>
                <strong>{kw.term}</strong>{' '}
                {kw.category && <Badge tone="info">{kw.category}</Badge>}{' '}
                {kw.mandatory && <Badge tone="warning">Obligatoire</Badge>}{' '}
                {kw.excluded && <Badge tone="danger">Exclu</Badge>}{' '}
                {!kw.active && <Badge tone="neutral">Inactif</Badge>}
              </span>
              <span className="list__actions">
                <Button variant="secondary" size="sm" onClick={() => startEdit(kw)}>Modifier</Button>
                <Button variant="ghost" size="sm" onClick={() => toggle(kw, 'active')}>
                  {kw.active ? 'Désactiver' : 'Activer'}
                </Button>
                <Button variant="ghost" size="sm" onClick={() => handleDelete(kw)}>Supprimer</Button>
              </span>
            </li>
          ))}
        </ul>
      )}
    </Modal>
  );
}
