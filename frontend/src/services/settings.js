import { apiFetch } from './api';

export function listSettings() {
  return apiFetch('/settings/');
}

export function createSetting(payload) {
  return apiFetch('/settings/', { method: 'POST', body: payload });
}

export function updateSetting(key, value) {
  return apiFetch(`/settings/${encodeURIComponent(key)}`, { method: 'PUT', body: { value } });
}

export function deleteSetting(key) {
  return apiFetch(`/settings/${encodeURIComponent(key)}`, { method: 'DELETE' });
}
