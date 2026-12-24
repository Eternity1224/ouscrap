import { clearToken, getToken } from './api';

const API_BASE = import.meta.env.VITE_API_URL || '/api/v1';

/** Téléchargé un export (csv ou json) en conservant le jeton d'authentification. */
export async function downloadExport(format, { skip = 0, limit = 1000 } = {}) {
  const token = getToken();
  const res = await fetch(`${API_BASE}/exports/${format}?skip=${skip}&limit=${limit}`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  if (res.status === 401) {
    clearToken();
    window.dispatchEvent(new Event('auth:logout'));
    throw new Error('Session expiree');
  }
  if (!res.ok) throw new Error("Échec de l'export");
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `documents.${format}`;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}
