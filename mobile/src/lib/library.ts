// ABOUTME: How the library is laid out: topics two to a row with how many exercises each holds, a search over topic
// ABOUTME: and exercise titles, a topic's own exercises before those under each subcategory, and the way to the player.

import type { Exercise, ExerciseGroup, Topic } from '@/types/exercise';

/** The player for an exercise, carrying its topic and type so the player takes their colours before it loads. */
export function playerRoute(exercise: Exercise) {
  return { pathname: '/exercises/player/[id]' as const, params: { id: exercise.id, topic: exercise.category, type: exercise.type ?? '' } };
}

/** Items two to a row, in order; an odd count leaves the last row with one. */
export function pairs<T>(items: T[]): T[][] {
  const rows: T[][] = [];
  for (let i = 0; i < items.length; i += 2) rows.push(items.slice(i, i + 2));
  return rows;
}

export function groupBySubcategory(exercises: Exercise[]): ExerciseGroup[] {
  const groups = new Map<string | null, Exercise[]>();
  for (const exercise of exercises) {
    groups.set(exercise.subcategory, [...(groups.get(exercise.subcategory) ?? []), exercise]);
  }
  return [...groups].map(([subcategory, grouped]) => ({ subcategory, exercises: grouped }));
}

/** How many exercises each topic owns, keyed by topic id. */
export function countByTopic(exercises: Exercise[]): Map<string, number> {
  const counts = new Map<string, number>();
  for (const exercise of exercises) counts.set(exercise.category, (counts.get(exercise.category) ?? 0) + 1);
  return counts;
}

export interface LibrarySearch {
  topics: Topic[];
  exercises: Exercise[];
}

/** The topics and exercises whose title contains the query, ignoring case; nothing for a blank query. */
export function searchLibrary(query: string, topics: Topic[], exercises: Exercise[]): LibrarySearch {
  const needle = query.trim().toLowerCase();
  if (needle === '') return { topics: [], exercises: [] };
  const matches = (title: string) => title.toLowerCase().includes(needle);
  return { topics: topics.filter((t) => matches(t.title)), exercises: exercises.filter((e) => matches(e.title)) };
}
