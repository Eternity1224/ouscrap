import Breadcrumbs from '../components/layout/Breadcrumbs';
import PageHeader from '../components/layout/PageHeader';
import Button from '../components/common/Button';
import Badge from '../components/common/Badge';
import Loading from '../components/common/Loading';
import EmptyState from '../components/common/EmptyState';
import Icon from '../components/common/Icon';
import { useSourcesQuery, useSourceMutations } from '../hooks/useSources';
import { useToast } from '../store/uiStore';
import { useAuth } from '../hooks/useAuth';

/** Gestion des sources de scraping. */
export default function Sources() {
  const addToast = useToast();
  const { user } = useAuth();
  const isAdmin = Boolean(user?.is_admin);
  const { data: sources = [], isLoading } = useSourcesQuery({ limit: 200 });
  const { updateSource, deleteSource } = useSourceMutations();

  const toggleActive = async (source) => {
    try {
      await updateSource.mutateAsync({
        id: source.id,
        payload: { name: source.name, url: source.url, type: source.type, active: !source.active },
      });
      addToast('Source mise à jour', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  const handleDelete = async (source) => {
    if (!window.confirm(`Supprimer la source "${source.name}" ?`)) return;
    try {
      await deleteSource.mutateAsync(source.id);
      addToast('Source supprimée', 'success');
    } catch (err) {
      addToast(err.message, 'danger');
    }
  };

  return (
    <>
      <Breadcrumbs items={[{ label: 'Sources' }]} />
      <PageHeader title="Sources" subtitle="Sites web utilises par les collectes." />

      <div className="stack">
        {!isAdmin && (
          <p className="alert alert--info">
            La gestion des sources est réservée aux administrateurs. Vous pouvez consulter la liste.
          </p>
        )}

        {isLoading ? (
          <Loading />
        ) : sources.length === 0 ? (
          <EmptyState title="Aucune source" message="Aucune source enregistrée." />
        ) : (
          <div className="table-wrap">
            <table className="table">
              <caption className="visually-hidden">Liste des sources</caption>
              <thead>
                <tr>
                  <th scope="col">Nom</th>
                  <th scope="col">URL</th>
                  <th scope="col">Type</th>
                  <th scope="col">Statut</th>
                  {isAdmin && <th scope="col">Actions</th>}
                </tr>
              </thead>
              <tbody>
                {sources.map((source) => (
                  <tr key={source.id}>
                    <td data-label="Nom"><strong>{source.name}</strong></td>
                    <td data-label="URL" className="table__truncate">
                      <a href={source.url} target="_blank" rel="noreferrer noopener">{source.url || 'Non renseignée'}</a>
                    </td>
                    <td data-label="Type"><Badge>{source.type}</Badge></td>
                    <td data-label="Statut">
                      <Badge tone={source.active ? 'success' : 'neutral'}>{source.active ? 'Active' : 'Inactive'}</Badge>
                    </td>
                    {isAdmin && (
                      <td data-label="Actions">
                        <Button variant="secondary" size="sm" onClick={() => toggleActive(source)}>
                          {source.active ? 'Désactiver' : 'Activer'}
                        </Button>{' '}
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => handleDelete(source)}
                          title={`Supprimer ${source.name}`}
                          aria-label={`Supprimer la source ${source.name}`}
                        >
                          <Icon name="delete" /> Supprimer
                        </Button>
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </>
  );
}
