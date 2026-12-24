import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import * as keywordsApi from '../services/keywords';

export function useKeywordsQuery() {
  return useQuery({ queryKey: ['keywords'], queryFn: keywordsApi.listKeywords });
}

export function useKeywordMutations() {
  const qc = useQueryClient();
  const invalidate = () => {
    qc.invalidateQueries({ queryKey: ['keywords'] });
    // Les scores de pertinence des documents sont recalcules cote serveur.
    qc.invalidateQueries({ queryKey: ['documents'] });
    qc.invalidateQueries({ queryKey: ['dashboard'] });
  };
  const createKeyword = useMutation({ mutationFn: keywordsApi.createKeyword, onSuccess: invalidate });
  const updateKeyword = useMutation({
    mutationFn: ({ id, payload }) => keywordsApi.updateKeyword(id, payload),
    onSuccess: invalidate,
  });
  const deleteKeyword = useMutation({ mutationFn: keywordsApi.deleteKeyword, onSuccess: invalidate });
  return { createKeyword, updateKeyword, deleteKeyword };
}
