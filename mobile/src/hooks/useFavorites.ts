// ABOUTME: The exercises the signed-in account has marked favourite, kept on the device (there is no backend field): read the
// ABOUTME: list, ask about one exercise, and add, remove or toggle it.

import { FAVORITE_EXERCISES } from '@/lib/auth/account-keys';
import { toggled } from '@/lib/library-lists';
import { useStoredIds } from './useStoredIds';

export interface Favorites {
  ids: string[];
  loaded: boolean;
  isFavorite: (id: string) => boolean;
  add: (id: string) => Promise<void>;
  remove: (id: string) => Promise<void>;
  toggle: (id: string) => Promise<void>;
}

export function useFavorites(): Favorites {
  const { ids, loaded, save } = useStoredIds(FAVORITE_EXERCISES);
  return {
    ids,
    loaded,
    isFavorite: (id) => ids.includes(id),
    add: (id) => save(ids.includes(id) ? ids : [...ids, id]),
    remove: (id) => save(ids.filter((existing) => existing !== id)),
    toggle: (id) => save(toggled(ids, id)),
  };
}
