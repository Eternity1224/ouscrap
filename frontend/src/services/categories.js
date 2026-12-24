import { apiFetch } from './api';

export function listCategories() {
  return apiFetch('/categories/');
}

export function createCategory(payload) {
  return apiFetch('/categories/', { method: 'POST', body: payload });
}

export function updateCategory(id, payload) {
  return apiFetch(`/catégories/${id}`, { method: 'PUT', body: payload });
}

export function deleteCategory(id) {
  return apiFetch(`/catégories/${id}`, { method: 'DELETE' });
}
