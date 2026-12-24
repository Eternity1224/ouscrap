import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import Breadcrumbs from '../components/layout/Breadcrumbs';
import PageHeader from '../components/layout/PageHeader';
import Icon from '../components/common/Icon';
import StatCard from '../components/dashboard/StatCard';
import ValidityChart from '../components/dashboard/ValidityChart';
import CategoryChart from '../components/dashboard/CategoryChart';
import RegionChart from '../components/dashboard/RegionChart';
import RecentDocuments from '../components/dashboard/RecentDocuments';
import Loading from '../components/common/Loading';
import EmptyState from '../components/common/EmptyState';
import { apiFetch } from '../services/api';

/** Tableau de bord : indicateurs clés, répartitions et derniers documents. */
export default function Dashboard() {
  const { data, isLoading, isError, error } = useQuery({
    queryKey: ['dashboard'],
    queryFn: () => apiFetch('/dashboard/'),
  });

  const validity = data?.documents_by_validity || {};
  const validCount = validity.valid || 0;
  const expiringCount = validity.expiring || 0;
  const activeOffers = validCount + expiringCount;

  return (
    <div className="dashboard-shell">
      <Breadcrumbs items={[{ label: 'Tableau de bord' }]} />
      <PageHeader
        title="Tableau de bord"
        subtitle="Vue d'ensemble de votre veille."
        actions={
          <>
            <Link className="btn btn--secondary btn--md" to="/collections">
              <Icon name="sync" /> Lancer une collecte
            </Link>
            <Link className="btn btn--primary btn--md" to="/documents">
              <Icon name="description" /> Voir les documents
            </Link>
          </>
        }
      />
      {isLoading ? (
        <Loading />
      ) : isError ? (
        <EmptyState title="Erreur de chargement" message={error?.message} icon="warning" />
      ) : (
        <div className="dashboard-view">
          <section className="dashboard-stats" aria-label="Statistiques">
            <StatCard
              label="Documents"
              value={data.total_documents}
              hint="Dans votre veille"
              tone="primary"
              icon="description"
            />
            <StatCard
              label="Offres actives"
              value={activeOffers}
              hint="Valides ou à échéance proche"
              tone="success"
              icon="verified"
            />
            <StatCard
              label="Expirent bientôt"
              value={expiringCount}
              hint="Sous 7 jours"
              tone="warning"
              icon="schedule"
            />
            <StatCard
              label="Collectes"
              value={data.total_collections}
              hint={`${data.total_sources} source(s) disponible(s)`}
              tone="info"
              icon="sync"
            />
          </section>

          <div className="dashboard-panels">
            <ValidityChart data={data.documents_by_validity} />
            <CategoryChart data={data.documents_by_category} />
            <RegionChart data={data.documents_by_region} />
          </div>

          <RecentDocuments documents={data.recent_documents} />
        </div>
      )}
    </div>
  );
}
