import { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import Button from '../components/common/Button';
import Input from '../components/common/Input';
import { resetPassword } from '../services/auth';

/** Choix d'un nouveau mot de passe à partir du jeton reçu par e-mail. */
export default function ResetPassword() {
  const [searchParams] = useSearchParams();
  const token = searchParams.get('token') || '';
  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');
    setMessage('');
    if (!token) {
      setError('Lien de réinitialisation invalide ou expire.');
      return;
    }
    if (password.length < 8) {
      setError('Le mot de passe doit contenir au moins 8 caractères.');
      return;
    }
    if (password !== confirm) {
      setError('Les mots de passe ne correspondent pas.');
      return;
    }
    setBusy(true);
    try {
      await resetPassword(token, password);
      setMessage('Mot de passe mis à jour. Vous pouvez maintenant vous connecter.');
      setPassword('');
      setConfirm('');
    } catch (err) {
      setError(err.message || 'Echec de la réinitialisation');
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className="auth-page">
      <section className="card auth-card" aria-labelledby="reset-title">
        <h1 id="reset-title" className="auth-card__title">Nouveau mot de passe</h1>
        <p className="muted">Choisissez un mot de passe d'au moins 8 caractères.</p>
        {error && <div className="alert alert--danger" role="alert">{error}</div>}
        {message && <div className="alert alert--success" role="status">{message}</div>}
        <form className="form-stack" onSubmit={handleSubmit}>
          <Input
            label="Nouveau mot de passe"
            type="password"
            autoComplete="new-password"
            minLength={8}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
          <Input
            label="Confirmer le mot de passe"
            type="password"
            autoComplete="new-password"
            value={confirm}
            onChange={(e) => setConfirm(e.target.value)}
            required
          />
          <Button type="submit" loading={busy} disabled={!token}>Réinitialiser</Button>
        </form>
        <p className="auth-card__footer">
          <Link to="/login">Retour à la connexion</Link>
        </p>
      </section>
    </main>
  );
}
