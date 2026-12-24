import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import * as settingsApi from '../services/settings';

export function useSettingsQuery() {
  return useQuery({ queryKey: ['settings'], queryFn: settingsApi.listSettings });
}

export function useSettingMutations() {
  const qc = useQueryClient();
  const invalidate = () => qc.invalidateQueries({ queryKey: ['settings'] });
  const createSetting = useMutation({ mutationFn: settingsApi.createSetting, onSuccess: invalidate });
  const updateSetting = useMutation({
    mutationFn: ({ key, value }) => settingsApi.updateSetting(key, value),
    onSuccess: invalidate,
  });
  const deleteSetting = useMutation({ mutationFn: (key) => settingsApi.deleteSetting(key), onSuccess: invalidate });
  return { createSetting, updateSetting, deleteSetting };
}
