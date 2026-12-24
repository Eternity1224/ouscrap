import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import * as categoriesApi from '../services/categories';

export function useCategoriesQuery() {
  return useQuery({ queryKey: ['categories'], queryFn: categoriesApi.listCategories });
}

export function useCategoryMutations() {
  const qc = useQueryClient();
  const invalidate = () => qc.invalidateQueries({ queryKey: ['categories'] });
  const createCategory = useMutation({ mutationFn: categoriesApi.createCategory, onSuccess: invalidate });
  const updateCategory = useMutation({
    mutationFn: ({ id, payload }) => categoriesApi.updateCategory(id, payload),
    onSuccess: invalidate,
  });
  const deleteCategory = useMutation({ mutationFn: categoriesApi.deleteCategory, onSuccess: invalidate });
  return { createCategory, updateCategory, deleteCategory };
}
