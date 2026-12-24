/**
 * Couche HTTP unique du frontend.
 * - prefixe toutes les routes par /api/v1 (ou VITE_API_URL)
 * - ajouté le jeton Bearer
 * - centralise la gestion des erreurs et de l'expiration de session (401)
 */
const API_BASE = import.meta.env.VITE_API_URL || '/api/v1';
const TOKEN_KEY = 'ouscrap_token';

export class ApiError extends Error {
  constructor(message, status, details) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.details = details;
  }
}

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token) {
  if (token) localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
}

/** Construit une query string en ignorant les valeurs vides. */
export function buildQuery(params = {}) {
  const search = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value === undefined || value === null || value === '') return;
    search.set(key, String(value));
  });
  const qs = search.toString();
  return qs ? `?${qs}` : '';
}

async function parseError(res) {
  try {
    const data = await res.json();
    if (typeof data?.detail === 'string') return data.detail;
    if (Array.isArray(data?.detail)) return data.detail.map((d) => d.msg || JSON.stringify(d)).join(', ');
    return JSON.stringify(data);
  } catch {
    return res.statusText || 'Erreur serveur';
  }
}

export async function apiFetch(path, { method = 'GET', body, params, auth = true, headers = {} } = {}) {
  const url = `${API_BASE}${path}${buildQuery(params)}`;
  const options = { method, headers: { ...headers } };

  if (body instanceof URLSearchParams) {
    options.body = body;
    options.headers['Content-Type'] = 'application/x-www-form-urlencoded';
  } else if (body instanceof FormData) {
    options.body = body;
  } else if (body !== undefined) {
    options.headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(body);
  }

  if (auth) {
    const token = getToken();
    if (token) options.headers.Authorization = `Bearer ${token}`;
  }

  let res;
  try {
    res = await fetch(url, options);
  } catch {
    throw new ApiError('Impossible de joindre le serveur', 0);
  }

  if (res.status === 401 && auth) {
    clearToken();
    window.dispatchEvent(new Event('auth:logout'));
  }

  if (!res.ok) {
    throw new ApiError(await parseError(res), res.status);
  }

  if (res.status === 204) return null;
  const contentType = res.headers.get('content-type') || '';
  if (contentType.includes('application/json')) return res.json();
  return res.text();
}
