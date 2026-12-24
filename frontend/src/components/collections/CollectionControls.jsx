import { useState } from 'react';
import Button from '../common/Button';

/**
 * Formulaire de lancement d'une collecte.
 * Pas de profil : la collecte s'appuie sur les mots-clés actifs et les catégories de l'utilisateur.
 */
export default function CollectionControls({ sources = [], onRun, running = false }) {
  const [selectedSources, setSelectedSources] = useState([]);

  const toggleSource = (name) => {
    setSelectedSources((prev) => (prev.includes(name) ? prev.filter((s) => s !== name) : [...prev, name]));
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    onRun(selectedSources);
  };

  return (
    <form className="card collection-controls" onSubmit={handleSubmit}>
      <h2 className="card__title">Lancer une collecte</h2>
      <p className="muted">
        Les documents collectés sont classés avec vos catégories et notés selon la pertinence de vos mots-clés actifs.
      </p>
      <fieldset className="collection-controls__sources">
        <legend>Sources (toutes les actives si aucune cochée)</legend>
        <div className="collection-controls__checks">
          {sources.map((src) => (
            <label key={src.id} className="checkbox">
              <input
                type="checkbox"
                checked={selectedSources.includes(src.name)}
                onChange={() => toggleSource(src.name)}
              />
              <span>{src.name}</span>
            </label>
          ))}
        </div>
      </fieldset>
      <div className="collection-controls__actions">
        <Button type="submit" loading={running}>
          Lancer la collecte
        </Button>
      </div>
    </form>
  );
}
