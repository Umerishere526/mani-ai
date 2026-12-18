// ABOUTME: Records an exercise as the signed-in account's most recently used on the device, so Recently Used on the
// ABOUTME: Library Home lists it first; the player records every opening, however it was reached.

import AsyncStorage from '@react-native-async-storage/async-storage';
import { signedInKey } from './account-storage';
import { RECENT_EXERCISES } from './auth/account-keys';
import { parseIds, withRecent } from './library-lists';

export async function recordRecentExercise(id: string): Promise<void> {
  const key = signedInKey(RECENT_EXERCISES);
  if (key === null) return;
  try {
    const ids = parseIds(await AsyncStorage.getItem(key));
    await AsyncStorage.setItem(key, JSON.stringify(withRecent(ids, id)));
  } catch {
    // The player still opens; the device just will not list this one under Recently Used.
  }
}

