// ABOUTME: The storage key holding the signed-in account's own copy of something kept on the device.
// ABOUTME: Null when nobody is signed in: there is then no account to keep it for.

import { sessionManager } from '@/lib/api';
import { accountKey } from '@/lib/auth/account-keys';

export function signedInKey(name: string): string | null {
  const userId = sessionManager.getState().session?.user?.id;
  return userId ? accountKey(name, userId) : null;
}
