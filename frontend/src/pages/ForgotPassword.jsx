import { useState } from 'react';
import { Link } from 'react-router-dom';
import Button from '../components/common/Button';
import Input from '../components/common/Input';
import { forgotPassword } from '../services/auth';

/** Demande de réinitialisation du mot de passe par e-mail. */
export default function ForgotPassword() {
  const [email, setEmail] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');
    setMessage('');
    setBusy(true);
    try {
      const data = await forgotPassword(email);
      setMessage(data.message || 'Si un compte existe pour cet e-mail, un lien de réinitialisation a été envoyé.');
    } catch (err) {
      setError(err.message || "Échec de l'envoi");
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className="auth-page">
      <section className="card auth-card" aria-labelledby="forgot-title">
        <h1 id="forgot-title" className="auth-card__title">Mot de passe oublié</h1>
        <p className="muted">Saisissez votre e-mail pour recevoir un lien de réinitialisation.</p>
        {error && <div className="alert alert--danger" role="alert">{error}</div>}
        {message && <div className="alert alert--success" role="status">{message}</div>}
        <form className="form-stack" onSubmit={handleSubmit}>
          <Input label="Email" type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          <Button type="submit" loading={busy}>Envoyer le lien</Button>
        </form>
        <p className="auth-card__footer">
          <Link to="/login">Retour à la connexion</Link>
        </p>
      </section>
    </main>
  );
}
