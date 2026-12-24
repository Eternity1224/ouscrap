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

export function runCollection() {
  // Sans profil : le backend utilise toutes les sources actives, les mots-clés actifs
  // et les catégories de l'utilisateur.
  return apiFetch('/collections/run', { method: 'POST', body: {} });
}

export function getCollectionResults(id, params = {}) {
  return apiFetch(`/collections/${id}/results${buildQuery(params)}`);
}

export function deleteCollection(id) {
  return apiFetch(`/collections/${id}`, { method: 'DELETE' });
}
