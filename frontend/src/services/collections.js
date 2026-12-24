import { apiFetch, buildQuery } from './api';

export function listCollections(params = {}) {
  return apiFetch(`/collections/${buildQuery(params)}`);
}

export function createCollection(payload) {
  return apiFetch('/collections/', { method: 'POST', body: payload });
}

export function getCollection(id) {
  return apiFetch(`/collections/${id}`);
}

export function runCollection(sources) {
  // Sans profil : le backend utilise les mots-clés actifs et les catégories de l'utilisateur.
  const payload = {};
  if (sources && sources.length) payload.sources = sources;
  return apiFetch('/collections/run', { method: 'POST', body: payload });
}

export function getCollectionResults(id, params = {}) {
  return apiFetch(`/collections/${id}/results${buildQuery(params)}`);
}

export function deleteCollection(id) {
  return apiFetch(`/collections/${id}`, { method: 'DELETE' });
}
