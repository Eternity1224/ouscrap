import Button from '../common/Button';

/**
 * Formulaire de lancement d'une collecte.
 * Sans profil : la collecte s'appuie sur toutes les sources actives, les mots-clés actifs
 * et les catégories de l'utilisateur.
 */
export default function CollectionControls({ onRun, running = false }) {
  const handleSubmit = (event) => {
    event.preventDefault();
    onRun();
  };

  return (
    <form className="card collection-controls" onSubmit={handleSubmit}>
      <h2 className="card__title">Lancer une collecte</h2>
      <p className="muted">
        Les documents collectés sont classés avec vos catégories et notés selon la pertinence de vos mots-clés actifs.
      </p>
      <div className="collection-controls__actions">
        <Button type="submit" loading={running}>
          Lancer la collecte
        </Button>
      </div>
    </form>
  );
}
