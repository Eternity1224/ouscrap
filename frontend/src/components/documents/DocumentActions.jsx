import Button from '../common/Button';
import Icon from '../common/Icon';

/** Boutons d'action sur un document : favori, archivé, suppression. */
export default function DocumentActions({ document, onToggleFavorite, onToggleArchive, onDelete, busy = false }) {
  return (
    <div className="doc-actions">
      <Button
        variant="ghost"
        size="sm"
        onClick={() => onToggleFavorite?.(document)}
        disabled={busy}
        aria-label={document.favorite ? 'Retirer des favoris' : 'Ajouter aux favoris'}
        title={document.favorite ? 'Retirer des favoris' : 'Ajouter aux favoris'}
      >
        <Icon name="star" filled={document.favorite} />
      </Button>
      <Button
        variant="ghost"
        size="sm"
        onClick={() => onToggleArchive?.(document)}
        disabled={busy}
        aria-label={document.archived ? 'Desarchiver' : 'Archiver'}
        title={document.archived ? 'Desarchiver' : 'Archiver'}
      >
        <Icon name="archive" filled={document.archived} />
      </Button>
      {onDelete && (
        <Button
          variant="ghost"
          size="sm"
          onClick={() => onDelete(document)}
          disabled={busy}
          title="Supprimer"
          aria-label="Supprimer"
        >
          <Icon name="delete" />
        </Button>
      )}
    </div>
  );
}
