import { useEffect, useState } from 'react';
import Modal from '../common/Modal';
import Button from '../common/Button';
import Input from '../common/Input';
import Select from '../common/Select';
import { useCreateDocument } from '../../hooks/useDocuments';
import { useCategoriesQuery } from '../../hooks/useCategories';
import { useToast } from '../../store/uiStore';

const EMPTY = { title: '', original_url: '', source: '', category: '', content: '', summary: '' };

/** Création manuelle d'un document. */
export default function DocumentFormModal({ open, onClose }) {
  const { createDocument, isPending } = useCreateDocument();
  const { data: categories = [] } = useCategoriesQuery();
  const addToast = useToast();
  const [form, setForm] = useState(EMPTY);

  useEffect(() => {
    if (open) setForm(EMPTY);
  }, [open]);

  const setField = (key) => (e) => setForm((prev) => ({ ...prev, [key]: e.target.value }));

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!form.title.trim() || !form.original_url.trim() || !form.source.trim()) return;
    try {
      await createDocument.mutateAsync({
        title: form.title.trim(),
        original_url: form.original_url.trim(),
        source: form.source.trim(),
        category: form.category || null,
        content: form.content || null,
        summary: form.summary || null,
      });
      addToast('Document ajouté', 'success');
      onClose();
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  return (
    <Modal open={open} title="Nouveau document" onClose={onClose} size="lg">
      <form className="form-stack" onSubmit={handleSubmit}>
        <Input label="Titre" value={form.title} onChange={setField('title')} required maxLength={500} />
        <Input label="URL d'origine" type="url" value={form.original_url} onChange={setField('original_url')} required maxLength={2000} />
        <Input label="Source" value={form.source} onChange={setField('source')} required maxLength={200} placeholder="ex: free-work" />
        <Select label="Catégorie" value={form.category} onChange={setField('category')}>
          <option value="">Sans catégorie</option>
          {categories.map((cat) => (
            <option key={cat.id} value={cat.name}>{cat.name}</option>
          ))}
        </Select>
        <Input label="Résumé" value={form.summary} onChange={setField('summary')} maxLength={500} />
        <div className="field">
          <label className="field__label" htmlFor="doc-content">Contenu</label>
          <textarea id="doc-content" className="input textarea" rows={5} value={form.content} onChange={setField('content')} />
        </div>
        <div className="modal-actions">
          <Button type="submit" loading={isPending}>Créer</Button>
          <Button variant="ghost" onClick={onClose}>Annuler</Button>
        </div>
      </form>
    </Modal>
  );
}
