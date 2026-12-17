// ABOUTME: Keeps on the device where the signed-in account left each exercise, so opening it again picks up there
// ABOUTME: (Manasa, 2026-12-15); a failure to read or write only means it starts from the beginning.

import AsyncStorage from '@react-native-async-storage/async-storage';
import { signedInKey } from './account-storage';
import { EXERCISE_POSITIONS } from './auth/account-keys';
import { parsePositions, positionOf, withPosition } from './exercise-position';

/** Where exercise `id` was left, or null. */
export async function readPosition(id: string): Promise<number | null> {
  const key = signedInKey(EXERCISE_POSITIONS);
  if (key === null) return null;
  try {
    return positionOf(parsePositions(await AsyncStorage.getItem(key)), id);
  } catch {
    return null;
  }
}

/** Records exercise `id` left at `seconds`; null forgets it, once it was finished. */
export async function keepPosition(id: string, seconds: number | null): Promise<void> {
  const key = signedInKey(EXERCISE_POSITIONS);
  if (key === null) return;
  try {
    const positions = parsePositions(await AsyncStorage.getItem(key));
    await AsyncStorage.setItem(key, JSON.stringify(withPosition(positions, id, seconds)));
  } catch {
    // It still plays; it will just start from the beginning next time.
  }
}
