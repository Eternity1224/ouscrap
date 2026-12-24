import { NavLink } from 'react-router-dom';
import { APP_NAME, NAV_ITEMS } from '../../utils/constants';
import { useUiStore } from '../../store/uiStore';
import Icon from '../common/Icon';

/** Navigation principale (landmark <nav>). */
export default function Sidebar() {
  const sidebarOpen = useUiStore((s) => s.sidebarOpen);
  const closeSidebar = useUiStore((s) => s.closeSidebar);

  const handleNavClick = () => {
    // Sur mobile la sidebar est un tiroir : on la referme apres navigation.
    // Sur grand ecran elle reste affichee (repli uniquement via le burger).
    if (window.innerWidth <= 960) closeSidebar();
  };

  return (
    <aside
      id="app-sidebar"
      className={`sidebar ${sidebarOpen ? 'sidebar--open' : 'sidebar--closed'}`.trim()}
      aria-label="Navigation principale"
    >
      <div className="sidebar__brand">
        <span className="sidebar__logo" aria-hidden="true">O</span>
        <span className="sidebar__name">{APP_NAME}</span>
      </div>
      <nav className="sidebar__nav">
        <ul className="sidebar__list">
          {NAV_ITEMS.map((item) => (
            <li key={item.to}>
              <NavLink
                to={item.to}
                className={({ isActive }) => `sidebar__link ${isActive ? 'sidebar__link--active' : ''}`.trim()}
                onClick={handleNavClick}
              >
                <Icon name={item.icon} className="sidebar__icon" />
                <span>{item.label}</span>
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
      <p className="sidebar__footer">Veille &amp; collecte</p>
    </aside>
  );
}
