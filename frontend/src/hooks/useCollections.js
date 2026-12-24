import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import * as collectionsApi from '../services/collections';

export function useCollectionsQuery(params) {
  return useQuery({
    queryKey: ['collections', params],
    queryFn: () => collectionsApi.listCollections(params),
  });
}

export function useCollectionResults(id) {
  return useQuery({
    queryKey: ['collections', id, 'results'],
    queryFn: () => collectionsApi.getCollectionResults(id),
    enabled: Boolean(id),
  });
}

export function useRunCollection() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (sources) => collectionsApi.runCollection(sources),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['collections'] });
      qc.invalidateQueries({ queryKey: ['documents'] });
      qc.invalidateQueries({ queryKey: ['dashboard'] });
    },
  });
}

export function useDeleteCollection() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id) => collectionsApi.deleteCollection(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['collections'] }),
  });
}
