// ABOUTME: Keeps on the device the person's first day of Daily Practice, so their rotation starts at its first
// ABOUTME: exercise that day; a failure to read or write only means the rotation starts again from today.

import AsyncStorage from '@react-native-async-storage/async-storage';
import { localDay, parseFirstDay } from './daily-practice';

const FIRST_DAY_KEY = '@mani/daily_practice_first_day';

/** The kept first day, keeping `today` as it the first time it is asked for. */
export async function firstDailyPracticeDay(today: Date): Promise<number> {
  try {
    const kept = parseFirstDay(await AsyncStorage.getItem(FIRST_DAY_KEY));
    if (kept !== null) return kept;
    await AsyncStorage.setItem(FIRST_DAY_KEY, String(localDay(today)));
  } catch {
    // The rotation still shows; it just counts from today.
  }
  return localDay(today);
}
