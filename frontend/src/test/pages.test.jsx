import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import Sidebar from '../components/layout/Sidebar';
import ForgotPassword from '../pages/ForgotPassword';
import ResetPassword from '../pages/ResetPassword';
import { NAV_ITEMS } from '../utils/constants';

describe('navigation', () => {
  it("n'expose plus d'onglets Mots-cles ni Categories", () => {
    const targets = NAV_ITEMS.map((item) => item.to);
    expect(targets).not.toContain('/keywords');
    expect(targets).not.toContain('/categories');
    expect(targets).toContain('/documents');
  });

  it('affiche les entrees principales de la barre laterale', () => {
    render(
      <MemoryRouter>
        <Sidebar />
      </MemoryRouter>,
    );
    expect(screen.getByRole('link', { name: /Documents/ })).toHaveAttribute('href', '/documents');
    expect(screen.getByRole('link', { name: /Collectes/ })).toHaveAttribute('href', '/collections');
    expect(screen.queryByRole('link', { name: /Mots-clés/ })).not.toBeInTheDocument();
    expect(screen.queryByRole('link', { name: /Catégories/ })).not.toBeInTheDocument();
  });
});

describe('reinitialisation du mot de passe', () => {
  it('propose la demande de lien depuis la page Mot de passe oublie', () => {
    render(
      <MemoryRouter>
        <ForgotPassword />
      </MemoryRouter>,
    );
    expect(screen.getByRole('heading', { name: 'Mot de passe oublié' })).toBeInTheDocument();
    expect(screen.getByLabelText('Email')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Envoyer le lien' })).toBeInTheDocument();
  });

  it('desactive la validation sans jeton sur la page Nouveau mot de passe', () => {
    render(
      <MemoryRouter initialEntries={['/reset-password']}>
        <ResetPassword />
      </MemoryRouter>,
    );
    expect(screen.getByRole('heading', { name: 'Nouveau mot de passe' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Réinitialiser' })).toBeDisabled();
  });
});
