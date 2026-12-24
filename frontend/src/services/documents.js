import { apiFetch, buildQuery } from './api';

export function listDocuments(params = {}) {
  return apiFetch(`/documents/${buildQuery(params)}`);
}

export function searchDocuments(params = {}) {
  return apiFetch(`/documents/search${buildQuery(params)}`);
}

export function getDocument(id) {
  return apiFetch(`/documents/${id}`);
}

export function createDocument(payload) {
  return apiFetch('/documents/', { method: 'POST', body: payload });
}

export function updateDocument(id, payload) {
  return apiFetch(`/documents/${id}`, { method: 'PUT', body: payload });
}

export function deleteDocument(id) {
  return apiFetch(`/documents/${id}`, { method: 'DELETE' });
}

export function listNotes(documentId) {
  return apiFetch(`/documents/${documentId}/notes`);
}

export function createNote(documentId, content) {
  return apiFetch(`/documents/${documentId}/notes`, { method: 'POST', body: { content } });
}

export function updateNote(documentId, noteId, content) {
  return apiFetch(`/documents/${documentId}/notes/${noteId}`, { method: 'PUT', body: { content } });
}

export function deleteNote(documentId, noteId) {
  return apiFetch(`/documents/${documentId}/notes/${noteId}`, { method: 'DELETE' });
}
