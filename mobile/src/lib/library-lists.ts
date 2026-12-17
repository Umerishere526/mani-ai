// ABOUTME: The person's own lists on the device — the exercises opened most recently and the ones marked favourite —
// ABOUTME: as pure operations on an ordered list of exercise ids, and each list in the order the Library shows it.

import type { Exercise } from '@/types/exercise';
import { inTypeOrder } from './library';

export const RECENT_LIMIT = 20;

/** The id moved (or added) to the front, no duplicates, the list cut to `limit`. */
export function withRecent(ids: string[], id: string, limit = RECENT_LIMIT): string[] {
  return [id, ...ids.filter((existing) => existing !== id)].slice(0, limit);
}

/** The id added to the end, or removed if it was already in the list. */
export function toggled(ids: string[], id: string): string[] {
  return ids.includes(id) ? ids.filter((existing) => existing !== id) : [...ids, id];
}

/** The listed items in the order of `ids`, skipping ids the catalog no longer has. */
export function inOrder<T extends { id: string }>(ids: string[], items: T[]): T[] {
  const byId = new Map(items.map((item) => [item.id, item]));
  return ids.flatMap((id) => {
    const item = byId.get(id);
    return item ? [item] : [];
  });
}

export type PersonalList = 'recent' | 'favorites';

/** A list's exercises as the Library shows them: Recently Used latest first; Favorites by exercise type in a topic's
 * order, Breathing first and Movement last, each type in the order marked (Manasa, 2026-12-16). */
export function shownList(list: PersonalList, ids: string[], catalog: Exercise[]): Exercise[] {
  const exercises = inOrder(ids, catalog);
  return list === 'favorites' ? inTypeOrder(exercises) : exercises;
}

/** The ids as stored (a JSON array of strings); anything else reads as an empty list. */
export function parseIds(value: string | null): string[] {
  try {
    const parsed: unknown = JSON.parse(value ?? '[]');
    return Array.isArray(parsed) ? parsed.filter((id): id is string => typeof id === 'string') : [];
  } catch {
    return [];
  }
}
