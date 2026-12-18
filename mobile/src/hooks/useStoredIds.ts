// ABOUTME: An ordered list of ids the device keeps for the signed-in account, read again whenever the screen comes
// ABOUTME: into focus so a change made on another screen shows without a reload; empty while nobody is signed in.

import { useCallback, useState } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { useFocusEffect } from 'expo-router';
import { accountKey } from '@/lib/auth/account-keys';
import { parseIds } from '@/lib/library-lists';
import { useSession } from './useSession';

export interface StoredIds {
  ids: string[];
  /** False until the first read has settled. */
  loaded: boolean;
  save: (next: string[]) => Promise<void>;
}

export function useStoredIds(name: string): StoredIds {
  const userId = useSession().session?.user?.id;
  const key = userId ? accountKey(name, userId) : null;
  const [ids, setIds] = useState<string[]>([]);
  const [loaded, setLoaded] = useState(false);

  useFocusEffect(
    useCallback(() => {
      let current = true;
      if (key === null) {
        setIds([]);
        setLoaded(true);
        return;
      }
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
      if (key === null) return;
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
