import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import * as documentsApi from '../services/documents';

export function useDocumentsQuery(params) {
  return useQuery({
    queryKey: ['documents', 'search', params],
    queryFn: () => documentsApi.searchDocuments(params),
    placeholderData: (prev) => prev,
  });
}

export function useDocumentQuery(id) {
  return useQuery({
    queryKey: ['documents', 'detail', id],
    queryFn: () => documentsApi.getDocument(id),
    enabled: Boolean(id),
  });
}

export function useCreateDocument() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: documentsApi.createDocument,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['documents'] }),
  });
}

export function useUpdateDocument() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, payload }) => documentsApi.updateDocument(id, payload),
    onSuccess: (data, vars) => {
      qc.invalidateQueries({ queryKey: ['documents'] });
      qc.invalidateQueries({ queryKey: ['favorites'] });
      qc.invalidateQueries({ queryKey: ['archives'] });
      qc.setQueryData(['documents', 'detail', vars.id], data);
    },
  });
}

export function useDeleteDocument() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id) => documentsApi.deleteDocument(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['documents'] }),
  });
}

export function useDocumentNotes(documentId) {
  const qc = useQueryClient();
  const notesQuery = useQuery({
    queryKey: ['documents', documentId, 'notes'],
    queryFn: () => documentsApi.listNotes(documentId),
    enabled: Boolean(documentId),
  });

  const createNote = useMutation({
    mutationFn: (content) => documentsApi.createNote(documentId, content),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['documents', documentId, 'notes'] }),
  });
  const updateNote = useMutation({
    mutationFn: ({ noteId, content }) => documentsApi.updateNote(documentId, noteId, content),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['documents', documentId, 'notes'] }),
  });
  const deleteNote = useMutation({
    mutationFn: (noteId) => documentsApi.deleteNote(documentId, noteId),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['documents', documentId, 'notes'] }),
  });

  return { notesQuery, createNote, updateNote, deleteNote };
}
