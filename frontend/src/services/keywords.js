import { apiFetch } from './api';

export function listKeywords() {
  return apiFetch('/keywords/');
}

export function createKeyword(payload) {
  return apiFetch('/keywords/', { method: 'POST', body: payload });
}

export function updateKeyword(id, payload) {
  return apiFetch(`/keywords/${id}`, { method: 'PUT', body: payload });
}

export function deleteKeyword(id) {
  return apiFetch(`/keywords/${id}`, { method: 'DELETE' });
}
