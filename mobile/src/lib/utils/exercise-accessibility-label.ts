// ABOUTME: An exercise's meta line (its type and length, or Coming soon before it is recorded) and the screen-reader
// ABOUTME: label for its row or card: title then the meta line, in the order they are shown.

import en from '@/dictionaries/en.json';
import type { Exercise } from '@/types/exercise';
import { formatShortLength } from './format-duration';

/** How long a recorded exercise runs, as "4 min"; null when it has no length. */
export function exerciseLength(exercise: Exercise): string | null {
  return exercise.durationMinutes === null ? null : formatShortLength(exercise.durationMinutes);
}

export function exerciseMeta(exercise: Exercise): string[] {
  if (!exercise.recorded) return [en.exercises.comingSoonItem];
  return [exercise.type, exerciseLength(exercise)].filter((part): part is string => Boolean(part));
}

export function exerciseAccessibilityLabel(exercise: Exercise): string {
  return [exercise.title, ...exerciseMeta(exercise)].join(', ');
}
