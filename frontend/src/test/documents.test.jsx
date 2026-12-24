import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import DocumentTable from '../components/documents/DocumentTable';
import DocumentFilters from '../components/documents/DocumentFilters';
import ValidityBadge from '../components/documents/ValidityBadge';
import { getValidity } from '../utils/validity';

const NOW = new Date('2026-12-23T12:00:00Z').getTime();

describe('validite des offres', () => {
  it('calcule les statuts et le temps restant', () => {
    expect(getValidity(null, NOW)).toMatchObject({ status: 'unknown', label: 'Sans date limite' });
    expect(getValidity('2026-12-20T12:00:00Z', NOW)).toMatchObject({
      status: 'expired',
      label: 'Expirée',
      remaining: 'Expirée depuis 3 j',
    });
    expect(getValidity('2026-12-26T12:00:00Z', NOW)).toMatchObject({
      status: 'expiring',
      label: 'Expire bientôt',
      remaining: 'Se termine dans 3 j',
    });
    expect(getValidity('2027-01-22T12:00:00Z', NOW)).toMatchObject({
      status: 'valid',
      label: 'Valide',
      remaining: 'Se termine dans 30 j',
    });
  });

  it('affiche le badge de validite', () => {
    render(<ValidityBadge deadline="2027-01-22T12:00:00Z" />);
    expect(screen.getByText('Valide')).toBeInTheDocument();
    expect(screen.getByText(/Se termine dans/)).toBeInTheDocument();
  });

  it('remplace la categorie par la validite dans le tableau et retire Non lu', () => {
    const doc = {
      id: 1,
      title: 'Offre de test',
      source: 'marches-publics',
      category: 'Marche public / Cybersecurite',
      deadline: '2027-01-22T12:00:00Z',
      relevance_score: 0.5,
      read_status: false,
      collection_date: '2026-12-23T10:00:00Z',
    };
    render(
      <MemoryRouter>
        <DocumentTable
          documents={[doc]}
          onToggleFavorite={vi.fn()}
          onToggleArchive={vi.fn()}
          onDelete={vi.fn()}
          busyId={null}
        />
      </MemoryRouter>,
    );
    expect(screen.getByRole('columnheader', { name: 'Validité' })).toBeInTheDocument();
    expect(screen.queryByText('Marche public / Cybersecurite')).not.toBeInTheDocument();
    expect(screen.queryByText('Non lu')).not.toBeInTheDocument();
    expect(screen.getByText('Valide')).toBeInTheDocument();
  });
});

describe('filtres des documents', () => {
  it('ne propose plus categorie, non lu ni tri manuel', () => {
    render(<DocumentFilters filters={{ favorite: '', archived: '' }} onChange={vi.fn()} />);
    expect(screen.queryByLabelText(/Catégorie/)).not.toBeInTheDocument();
    expect(screen.queryByLabelText(/Lecture/)).not.toBeInTheDocument();
    expect(screen.queryByLabelText(/Non lus/)).not.toBeInTheDocument();
    expect(screen.queryByLabelText(/Trier par/)).not.toBeInTheDocument();
    expect(screen.getByLabelText('Favoris')).toBeInTheDocument();
    expect(screen.getByLabelText('Archivage')).toBeInTheDocument();
  });
});
