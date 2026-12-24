import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import * as sourcesApi from '../services/sources';

export function useSourcesQuery(params) {
  return useQuery({ queryKey: ['sources', params], queryFn: () => sourcesApi.listSources(params) });
}

export function useSourceMutations() {
  const qc = useQueryClient();
  const invalidate = () => qc.invalidateQueries({ queryKey: ['sources'] });
  const createSource = useMutation({ mutationFn: sourcesApi.createSource, onSuccess: invalidate });
  const updateSource = useMutation({
    mutationFn: ({ id, payload }) => sourcesApi.updateSource(id, payload),
    onSuccess: invalidate,
  });
  const deleteSource = useMutation({ mutationFn: (id) => sourcesApi.deleteSource(id), onSuccess: invalidate });
  return { createSource, updateSource, deleteSource };
}
