import { useEffect, useState } from 'react';
import Modal from '../common/Modal';
import Button from '../common/Button';
import Input from '../common/Input';
import Loading from '../common/Loading';
import EmptyState from '../common/EmptyState';
import { useSettingsQuery, useSettingMutations } from '../../hooks/useSettings';
import { useToast } from '../../store/uiStore';
import { changePassword } from '../../services/auth';

function SettingRow({ setting, onSave, onDelete }) {
  const [value, setValue] = useState(setting.value || '');
  useEffect(() => setValue(setting.value || ''), [setting.value]);
  return (
    <li className="list__item">
      <strong>{setting.key}</strong>
      <span className="list__actions">
        <input className="input input--inline" value={value} onChange={(e) => setValue(e.target.value)} aria-label={`Valeur de ${setting.key}`} />
        <Button variant="secondary" size="sm" onClick={() => onSave(setting.key, value)}>Enregistrer</Button>
        <Button variant="ghost" size="sm" onClick={() => onDelete(setting.key)}>Supprimer</Button>
      </span>
    </li>
  );
}

/** Réglages utilisateur : planification, mot de passe et clés/valeurs. */
export default function SettingsModal({ open, onClose }) {
  const { data: settings = [], isLoading } = useSettingsQuery();
  const { createSetting, updateSetting, deleteSetting } = useSettingMutations();
  const addToast = useToast();
  const [key, setKey] = useState('');
  const [value, setValue] = useState('');
  const [scheduleEnabled, setScheduleEnabled] = useState(true);
  const [frequency, setFrequency] = useState('120');
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [passwordBusy, setPasswordBusy] = useState(false);

  useEffect(() => {
    if (!open) return;
    const enabled = settings.find((s) => s.key === 'schedule_enabled');
    const freq = settings.find((s) => s.key === 'schedule_frequency_minutes');
    setScheduleEnabled(enabled ? enabled.value.toLowerCase() === 'true' : true);
    setFrequency(freq?.value || '120');
  }, [open, settings]);

  const upsertSetting = async (settingKey, settingValue) => {
    const existing = settings.find((s) => s.key === settingKey);
    if (existing) {
      await updateSetting.mutateAsync({ key: settingKey, value: settingValue });
    } else {
      await createSetting.mutateAsync({ key: settingKey, value: settingValue });
    }
  };

  const handleCreate = async (event) => {
    event.preventDefault();
    if (!key.trim()) return;
    try {
      await createSetting.mutateAsync({ key: key.trim(), value: value.trim() || null });
      setKey('');
      setValue('');
      addToast('Réglage ajouté', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  const handleSave = async (k, v) => {
    try {
      await updateSetting.mutateAsync({ key: k, value: v });
      addToast('Réglage mis à jour', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  const handleDelete = async (k) => {
    try {
      await deleteSetting.mutateAsync(k);
      addToast('Réglage supprimé', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  const handleSaveSchedule = async (event) => {
    event.preventDefault();
    const minutes = Math.max(1, Number(frequency) || 120);
    try {
      await upsertSetting('schedule_enabled', scheduleEnabled ? 'true' : 'false');
      await upsertSetting('schedule_frequency_minutes', String(minutes));
      addToast('Planification mise à jour', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  const handlePasswordChange = async (event) => {
    event.preventDefault();
    if (newPassword.length < 8) {
      addToast('Le mot de passe doit contenir au moins 8 caractères.', 'danger');
      return;
    }
    if (newPassword !== confirmPassword) {
      addToast('Les mots de passe ne correspondent pas.', 'danger');
      return;
    }
    setPasswordBusy(true);
    try {
      await changePassword(currentPassword, newPassword);
      setCurrentPassword('');
      setNewPassword('');
      setConfirmPassword('');
      addToast('Mot de passe mis à jour', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    } finally {
      setPasswordBusy(false);
    }
  };

  return (
    <Modal open={open} title="Réglages" onClose={onClose} size="lg">
      <section className="stack">
        <h3 className="card__title">Planification des collectes</h3>
        <form className="stack" onSubmit={handleSaveSchedule}>
          <label className="checkbox">
            <input
              type="checkbox"
              checked={scheduleEnabled}
              onChange={(e) => setScheduleEnabled(e.target.checked)}
            />
            <span>Activer la collecte planifiée (nécessite Celery et Redis)</span>
          </label>
          <Input
            label="Intervalle de collecte (minutes)"
            type="number"
            min={1}
            step={1}
            value={frequency}
            onChange={(e) => setFrequency(e.target.value)}
            hint="Par défaut : toutes les 2 heures (120 minutes)."
          />
          <div>
            <Button type="submit" variant="secondary">Enregistrer la planification</Button>
          </div>
        </form>
      </section>

      <section className="stack">
        <h3 className="card__title">Changer le mot de passe</h3>
        <form className="form-stack" onSubmit={handlePasswordChange}>
          <Input
            label="Mot de passe actuel"
            type="password"
            autoComplete="current-password"
            value={currentPassword}
            onChange={(e) => setCurrentPassword(e.target.value)}
            required
          />
          <Input
            label="Nouveau mot de passe"
            type="password"
            autoComplete="new-password"
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
            required
          />
          <Input
            label="Confirmer le nouveau mot de passe"
            type="password"
            autoComplete="new-password"
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            required
          />
          <div>
            <Button type="submit" loading={passwordBusy}>Mettre à jour le mot de passe</Button>
          </div>
        </form>
      </section>

      <section className="stack">
        <h3 className="card__title">Autres réglages (clés / valeurs)</h3>
        <form className="form-inline" onSubmit={handleCreate}>
          <Input label="Clé" value={key} onChange={(e) => setKey(e.target.value)} required maxLength={100} />
          <Input label="Valeur" value={value} onChange={(e) => setValue(e.target.value)} maxLength={1000} />
          <Button type="submit" loading={createSetting.isPending}>Ajouter</Button>
        </form>
        {isLoading ? (
          <Loading />
        ) : settings.length === 0 ? (
          <EmptyState title="Aucun réglage" message="Ajoutez une clé et une valeur." />
        ) : (
          <ul className="list">
            {settings.map((setting) => (
              <SettingRow key={setting.id} setting={setting} onSave={handleSave} onDelete={handleDelete} />
            ))}
          </ul>
        )}
      </section>
    </Modal>
  );
}
