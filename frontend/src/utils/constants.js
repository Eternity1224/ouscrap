export const APP_NAME = 'OuScrap';

export const DOCUMENT_STATUS_LABELS = {
  read: 'Lu',
  unread: 'Non lu',
  favorite: 'Favori',
  archived: 'Archivé',
};

export const COLLECTION_STATUS_LABELS = {
  pending: 'En attente',
  running: 'En cours',
  completed: 'Terminée',
  failed: 'Échouée',
};

export const COLLECTION_STATUS_TONES = {
  pending: 'neutral',
  running: 'info',
  completed: 'success',
  failed: 'danger',
};

export const PAGE_SIZES = [10, 20, 50, 100];

export const NAV_ITEMS = [
  { to: '/dashboard', label: 'Tableau de bord', icon: 'dashboard' },
  { to: '/documents', label: 'Documents', icon: 'description' },
  { to: '/collections', label: 'Collectes', icon: 'sync' },
  { to: '/favorites', label: 'Favoris', icon: 'star' },
  { to: '/archives', label: 'Archives', icon: 'archive' },
  { to: '/sources', label: 'Sources', icon: 'rss_feed' },
];
