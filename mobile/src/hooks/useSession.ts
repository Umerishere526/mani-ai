// ABOUTME: Subscribes a component to the signed-in session, re-rendering on sign-in,
// ABOUTME: sign-out and token renewal.

import { useSyncExternalStore } from 'react';
import { sessionManager } from '@/lib/api';

export function useSession() {
  // Static web rendering has no stored session, so the server sees the same 'loading' state the app starts in.
  return useSyncExternalStore(sessionManager.subscribe, sessionManager.getState, sessionManager.getState);
}
