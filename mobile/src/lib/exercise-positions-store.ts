// ABOUTME: Keeps on the device where each exercise was left, so opening it again picks up there (Manasa, 2026-12-15);
// ABOUTME: a failure to read or write only means it starts from the beginning.

import AsyncStorage from '@react-native-async-storage/async-storage';
import { parsePositions, withPosition } from './exercise-position';

const POSITIONS_KEY = '@mani/exercise_positions';

/** Where exercise `id` was left, or null. */
export async function readPosition(id: string): Promise<number | null> {
  try {
    return parsePositions(await AsyncStorage.getItem(POSITIONS_KEY))[id] ?? null;
  } catch {
    return null;
  }
}

/** Records exercise `id` left at `seconds`; null forgets it, once it was finished. */
export async function keepPosition(id: string, seconds: number | null): Promise<void> {
  try {
    const positions = parsePositions(await AsyncStorage.getItem(POSITIONS_KEY));
    await AsyncStorage.setItem(POSITIONS_KEY, JSON.stringify(withPosition(positions, id, seconds)));
  } catch {
    // It still plays; it will just start from the beginning next time.
  }
}
