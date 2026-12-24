import { apiFetch, buildQuery } from './api';

export function listSources(params = {}) {
  return apiFetch(`/sources/${buildQuery(params)}`);
}

export function createSource(payload) {
  return apiFetch('/sources/', { method: 'POST', body: payload });
}

export function updateSource(id, payload) {
  // Le backend expose la mise à jour via POST /sources/{id}.
  return apiFetch(`/sources/${id}`, { method: 'POST', body: payload });
}

export function deleteSource(id) {
  return apiFetch(`/sources/${id}`, { method: 'DELETE' });
}
