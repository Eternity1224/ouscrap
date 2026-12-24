import { useEffect } from 'react';
import { Outlet } from 'react-router-dom';
import Sidebar from '../components/layout/Sidebar';
import Topbar from '../components/layout/Topbar';
import Toast from '../components/common/Toast';
import { useWebSocket } from '../hooks/useWebSocket';
import { useUiStore } from '../store/uiStore';

/** Coquille de l'application connectée : sidebar + topbar + contenu. */
export default function MainLayout() {
  const { connected } = useWebSocket();
  const sidebarOpen = useUiStore((s) => s.sidebarOpen);
  const closeSidebar = useUiStore((s) => s.closeSidebar);

  useEffect(() => {
    if (!sidebarOpen) return undefined;
    const onKeyDown = (event) => {
      if (event.key === 'Escape') closeSidebar();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [sidebarOpen, closeSidebar]);

  return (
    <div className="app-shell">
      <Sidebar />
      {sidebarOpen && (
        <button
          type="button"
          className="sidebar-backdrop"
          aria-label="Fermer le menu"
          onClick={closeSidebar}
        />
      )}
      <div className={`app-shell__main ${sidebarOpen ? '' : 'app-shell__main--no-sidebar'}`.trim()}>
        <Topbar wsConnected={connected} />
        <main className="app-content" id="contenu">
          <Outlet />
        </main>
      </div>
      <Toast />
    </div>
  );
}
