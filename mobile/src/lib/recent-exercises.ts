// ABOUTME: Records an exercise as the most recently used on the device, so Recently Used on the Library Home lists it
// ABOUTME: first; the player records every opening, however it was reached.

import AsyncStorage from '@react-native-async-storage/async-storage';
import { parseIds, withRecent } from './library-lists';

export const RECENT_EXERCISES_KEY = '@mani/recent_exercises';

export async function recordRecentExercise(id: string): Promise<void> {
  try {
    const ids = parseIds(await AsyncStorage.getItem(RECENT_EXERCISES_KEY));
    await AsyncStorage.setItem(RECENT_EXERCISES_KEY, JSON.stringify(withRecent(ids, id)));
  } catch {
    // The player still opens; the device just will not list this one under Recently Used.
  }
}

