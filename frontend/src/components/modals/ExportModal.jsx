import { useState } from 'react';
import Modal from '../common/Modal';
import Button from '../common/Button';
import { downloadExport } from '../../services/exports';
import { useToast } from '../../store/uiStore';

/** Téléchargement des documents au format CSV ou JSON. */
export default function ExportModal({ open, onClose }) {
  const addToast = useToast();
  const [busy, setBusy] = useState(null);

  const handleExport = async (format) => {
    setBusy(format);
    try {
      await downloadExport(format);
      addToast(`Export ${format.toUpperCase()} téléchargé`, 'success');
      onClose();
    } catch (err) {
      addToast(err.message, 'danger');
    } finally {
      setBusy(null);
    }
  };

  return (
    <Modal open={open} title="Exporter les documents" onClose={onClose}>
      <p className="muted">Choisissez le format du fichier à télécharger (vos documents uniquement).</p>
      <div className="modal-actions">
        <Button onClick={() => handleExport('csv')} loading={busy === 'csv'}>Exporter en CSV</Button>
        <Button variant="secondary" onClick={() => handleExport('json')} loading={busy === 'json'}>Exporter en JSON</Button>
      </div>
    </Modal>
  );
}
