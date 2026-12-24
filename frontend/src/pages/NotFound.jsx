import { Link } from 'react-router-dom';

/** Page 404. */
export default function NotFound() {
  return (
    <main className="auth-page">
      <section className="card auth-card notfound">
        <p className="notfound__code" aria-hidden="true">404</p>
        <h1>Page introuvable</h1>
        <p className="muted">La page demandée n'existe pas ou a été déplacée.</p>
        <Link className="btn btn--primary btn--md" to="/dashboard">Retour au tableau de bord</Link>
      </section>
    </main>
  );
}
