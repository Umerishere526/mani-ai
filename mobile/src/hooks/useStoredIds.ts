// ABOUTME: An ordered list of ids kept on the device under one AsyncStorage key, read again whenever the screen
// ABOUTME: comes into focus so a change made on another screen shows without a reload.

import { useCallback, useState } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { useFocusEffect } from 'expo-router';
import { parseIds } from '@/lib/library-lists';

export interface StoredIds {
  ids: string[];
  /** False until the first read has settled. */
  loaded: boolean;
  save: (next: string[]) => Promise<void>;
}

export function useStoredIds(key: string): StoredIds {
  const [ids, setIds] = useState<string[]>([]);
  const [loaded, setLoaded] = useState(false);

  useFocusEffect(
    useCallback(() => {
      let current = true;
      AsyncStorage.getItem(key)
        .then((value) => current && setIds(parseIds(value)))
        .catch(() => current && setIds([]))
        .finally(() => current && setLoaded(true));
      return () => {
        current = false;
      };
    }, [key]),
  );

  const save = useCallback(
    async (next: string[]) => {
      setIds(next);
      try {
        await AsyncStorage.setItem(key, JSON.stringify(next));
      } catch {
        // The list stays as shown; the device just will not remember it past this session.
      }
    },
    [key],
  );

  return { ids, loaded, save };
}
