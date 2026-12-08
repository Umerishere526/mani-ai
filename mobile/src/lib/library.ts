// ABOUTME: How the library is laid out: topics two to a row, each with its featured exercise, and a topic's own
// ABOUTME: exercises first, then the ones it lists from other topics under each subcategory, in the backend's order.

import type { Exercise, ExerciseGroup } from '@/types/exercise';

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

/** Each topic's featured exercise: the first of its own, in the portal's order, that has a recording to play. */
export function featuredByTopic(exercises: Exercise[]): Map<string, Exercise> {
  const featured = new Map<string, Exercise>();
  for (const exercise of exercises) {
    if (exercise.recorded && !featured.has(exercise.category)) featured.set(exercise.category, exercise);
  }
  return featured;
}
