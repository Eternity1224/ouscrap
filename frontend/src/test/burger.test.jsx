import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';

vi.mock('../hooks/useAuth', () => ({
  useAuth: () => ({ user: { email: 'test@example.com' }, logout: vi.fn() }),
}));

vi.mock('../components/modals/SettingsModal', () => ({
  default: () => null,
}));

// Imports apres les mocks.
import Sidebar from '../components/layout/Sidebar';
import Topbar from '../components/layout/Topbar';
import { useUiStore } from '../store/uiStore';

function renderLayout() {
  return render(
    <MemoryRouter>
      <Sidebar />
      <Topbar />
    </MemoryRouter>,
  );
}

describe('menu burger', () => {
  beforeEach(() => {
    useUiStore.setState({ sidebarOpen: true });
  });

  it('bascule la sidebar au clic sur le burger', () => {
    const { container } = renderLayout();
    const burger = screen.getByRole('button', { name: 'Fermer le menu' });
    const sidebar = container.querySelector('aside');

    expect(burger).toHaveAttribute('aria-expanded', 'true');
    expect(sidebar).toHaveClass('sidebar--open');

    fireEvent.click(burger);
    expect(screen.getByRole('button', { name: 'Ouvrir le menu' })).toHaveAttribute('aria-expanded', 'false');
    expect(sidebar).toHaveClass('sidebar--closed');
    expect(sidebar).not.toHaveClass('sidebar--open');

    fireEvent.click(screen.getByRole('button', { name: 'Ouvrir le menu' }));
    expect(sidebar).toHaveClass('sidebar--open');
  });

  it("n'affiche qu'un seul bouton de fermeture (burger de la topbar)", () => {
    renderLayout();
    const closeButtons = screen.getAllByRole('button', { name: /Fermer/ });
    expect(closeButtons).toHaveLength(1);
  });
});
