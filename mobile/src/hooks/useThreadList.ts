// ABOUTME: The signed-in account's conversations for the drawer's history, read from the backend each time the drawer
// ABOUTME: opens. The drawer outlives a sign-out, so a list read for another account is never shown.

import { listThreads } from '@/lib/api/threads';
import { threadFromWire } from '@/lib/chat';
import type { ThreadListItem } from '@/types/chat';
import { useState } from 'react';
import { useLoad } from './useLoad';
import { useSession } from './useSession';

export function useThreadList(visible: boolean): ThreadListItem[] {
  const userId = useSession().session?.user?.id ?? null;
  const [loadedFor, setLoadedFor] = useState<string | null>(null);
  const { data } = useLoad(visible && userId ? `threads:${userId}` : null, listThreads, () => setLoadedFor(userId));
  if (userId === null || loadedFor !== userId) return [];
  return data?.threads?.map(threadFromWire) ?? [];
}
