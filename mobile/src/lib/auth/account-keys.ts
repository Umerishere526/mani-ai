// ABOUTME: Names what the device keeps for one account (favourites, recently used exercises, where each was left)
// ABOUTME: and builds the storage key that holds it for that account alone, so the next account never reads it.

export const FAVORITE_EXERCISES = '@mani/favorite_exercises';
export const RECENT_EXERCISES = '@mani/recent_exercises';
export const EXERCISE_POSITIONS = '@mani/exercise_positions';

export const ACCOUNT_DATA = [FAVORITE_EXERCISES, RECENT_EXERCISES, EXERCISE_POSITIONS];

export function accountKey(name: string, userId: string): string {
  return `${name}:${userId}`;
}
