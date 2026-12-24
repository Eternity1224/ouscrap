import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../hooks/useAuth';
import { useUiStore } from '../../store/uiStore';
import Button from '../common/Button';
import Icon from '../common/Icon';
import SettingsModal from '../modals/SettingsModal';

/** Barre superieure : ouverture menu mobile, réglages, utilisateur, déconnexion. */
export default function Topbar({ wsConnected = false }) {
  const { user, logout } = useAuth();
  const toggleSidebar = useUiStore((s) => s.toggleSidebar);
  const sidebarOpen = useUiStore((s) => s.sidebarOpen);
  const navigate = useNavigate();
  const [busy, setBusy] = useState(false);
  const [settingsOpen, setSettingsOpen] = useState(false);

  const handleLogout = () => {
    setBusy(true);
    logout();
    navigate('/login', { replace: true });
  };

  return (
    <>
      <header className="topbar">
        <button
          type="button"
          className="topbar__menu btn btn--ghost btn--sm"
          onClick={toggleSidebar}
          aria-label={sidebarOpen ? 'Fermer le menu' : 'Ouvrir le menu'}
          aria-expanded={sidebarOpen}
          aria-controls="app-sidebar"
        >
          <Icon name={sidebarOpen ? 'close' : 'menu'} />
        </button>
        <div className="topbar__spacer" />
        <span
          className={`topbar__ws ${wsConnected ? 'topbar__ws--on' : ''}`.trim()}
          title={wsConnected ? 'Temps réel connecté' : 'Temps réel déconnecté'}
        >
          <Icon name="circle" filled />
        </span>
        {user && <span className="topbar__user">{user.email}</span>}
        <Button variant="ghost" size="sm" onClick={() => setSettingsOpen(true)}>
          Réglages
        </Button>
        <Button variant="ghost" size="sm" onClick={handleLogout} loading={busy}>
          Déconnexion
        </Button>
      </header>
      <SettingsModal open={settingsOpen} onClose={() => setSettingsOpen(false)} />
    </>
  );
}
