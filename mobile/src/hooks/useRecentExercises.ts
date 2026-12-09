// ABOUTME: The exercises the person opened most recently, newest first, as the device remembers them
// ABOUTME: (lib/recent-exercises.ts records each one as it opens).

import { RECENT_EXERCISES_KEY } from '@/lib/recent-exercises';
import { useStoredIds, type StoredIds } from './useStoredIds';

export function useRecentExercises(): Pick<StoredIds, 'ids' | 'loaded'> {
  const { ids, loaded } = useStoredIds(RECENT_EXERCISES_KEY);
  return { ids, loaded };
}
