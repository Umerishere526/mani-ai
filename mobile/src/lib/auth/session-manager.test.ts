// ABOUTME: Tests the session lifecycle against a scripted fake AuthService and an in-memory storage: restore, renewal
// ABOUTME: before expiry, sign-out on a dead session, offline, and whether a signed-out person is returning to this device.

import { ACCOUNT_DATA, accountKey } from './account-keys';
import { AuthError, type AuthService, type Session } from './session';
import { ACCOUNT_ON_DEVICE_KEY, createSessionManager, STORAGE_KEY, type KeyValueStorage } from './session-manager';

const NOW_MS = 1_800_000_000_000;
const NOW_S = NOW_MS / 1000;

function session(token: string, expiresAt = NOW_S + 3600): Session {
  return { accessToken: token, refreshToken: `refresh-${token}`, expiresAt, user: { id: 'u1', email: 'a@b.co' } };
}

class MemoryStorage implements KeyValueStorage {
  items = new Map<string, string>();
  async getItem(key: string) {
    return this.items.get(key) ?? null;
  }
  async setItem(key: string, value: string) {
    this.items.set(key, value);
  }
  async removeItem(key: string) {
    this.items.delete(key);
  }
}

class FakeAuth implements AuthService {
  refreshCalls = 0;
  refreshResult: () => Promise<Session> = async () => session('renewed');
  signUpResult: Session | null = null;
  async signUp() {
    return this.signUpResult;
  }
  async signIn() {
    return session('signed-in');
  }
  async refresh() {
    this.refreshCalls += 1;
    return this.refreshResult();
  }
  revokedTokens: string[] = [];
  signOutResult: () => Promise<void> = async () => {
    throw new AuthError('network');
  };
  async signOut(accessToken: string) {
    this.revokedTokens.push(accessToken);
    return this.signOutResult();
  }
}

function setup(stored?: Session | string) {
  const auth = new FakeAuth();
  const storage = new MemoryStorage();
  if (stored) storage.items.set(STORAGE_KEY, typeof stored === 'string' ? stored : JSON.stringify(stored));
  const manager = createSessionManager({ auth, storage, now: () => NOW_MS });
  return { auth, storage, manager };
}

it('restores a stored session, and treats an unreadable one as signed out', async () => {
  const restored = setup(session('kept'));
  await restored.manager.load();
  expect(restored.manager.getState()).toMatchObject({ status: 'signedIn', session: { accessToken: 'kept' } });

  const corrupt = setup('{not json');
  await corrupt.manager.load();
  expect(corrupt.manager.getState().status).toBe('signedOut');
});

it('renews a token about to expire once for concurrent callers, and stores the renewal', async () => {
  const { auth, storage, manager } = setup(session('old', NOW_S + 30));
  await manager.load();

  const tokens = await Promise.all([manager.getAccessToken(), manager.getAccessToken()]);

  expect(tokens).toEqual(['renewed', 'renewed']);
  expect(auth.refreshCalls).toBe(1);
  expect(JSON.parse(storage.items.get(STORAGE_KEY) ?? '{}').accessToken).toBe('renewed');
});

it('signs out when the auth service rejects the refresh token', async () => {
  const { auth, storage, manager } = setup(session('old', NOW_S - 10));
  auth.refreshResult = async () => {
    throw new AuthError('session_expired');
  };
  await manager.load();

  expect(await manager.refreshAccessToken()).toBeNull();
  expect(manager.getState().status).toBe('signedOut');
  expect(storage.items.has(STORAGE_KEY)).toBe(false);
});

it('keeps the session when a refresh fails because the device is offline', async () => {
  const { auth, manager } = setup(session('old', NOW_S + 30));
  auth.refreshResult = async () => {
    throw new AuthError('network');
  };
  await manager.load();

  expect(await manager.getAccessToken()).toBe('old');
  expect(manager.getState().status).toBe('signedIn');
});

it('stays signed out after a sign-up that must confirm its email first', async () => {
  const { manager } = setup();
  await manager.load();

  expect(await manager.signUp('a@b.co', 'password1')).toBe('confirmEmail');
  expect(manager.getState().status).toBe('signedOut');
});

it('forgets the session on sign-out even when revoking it fails', async () => {
  const { storage, manager } = setup(session('kept'));
  await manager.load();

  await manager.signOut();

  expect(manager.getState().status).toBe('signedOut');
  expect(storage.items.has(STORAGE_KEY)).toBe(false);
});

it('signs out at once without waiting for the server to revoke the session', async () => {
  const { auth, manager } = setup(session('kept'));
  await manager.load();
  auth.signOutResult = () => new Promise(() => undefined);

  await manager.signOut();

  expect(manager.getState().status).toBe('signedOut');
  expect(auth.revokedTokens).toEqual(['kept']);
});

it('treats someone signed out as returning once an account has signed in on this device, across launches', async () => {
  const fresh = setup();
  await fresh.manager.load();
  expect(fresh.manager.getState()).toMatchObject({ status: 'signedOut', returning: false });

  await fresh.manager.signIn('a@b.co', 'password1');
  await fresh.manager.signOut();
  expect(fresh.manager.getState()).toMatchObject({ status: 'signedOut', returning: true });

  const relaunched = createSessionManager({ auth: new FakeAuth(), storage: fresh.storage, now: () => NOW_MS });
  await relaunched.load();
  expect(relaunched.getState()).toMatchObject({ status: 'signedOut', returning: true });
});

it('marks the device for a session restored from storage, so signing out later still finds the account', async () => {
  const { storage, manager } = setup(session('kept'));
  await manager.load();
  await manager.signOut();

  expect(storage.items.has(ACCOUNT_ON_DEVICE_KEY)).toBe(true);
  expect(manager.getState()).toMatchObject({ status: 'signedOut', returning: true });
});

it('forgets the account on this device when it is deleted, so the next person starts as someone new', async () => {
  const { storage, manager } = setup(session('kept'));
  await manager.load();

  await manager.signOut({ accountDeleted: true });

  expect(manager.getState()).toMatchObject({ status: 'signedOut', returning: false });
  expect(storage.items.has(ACCOUNT_ON_DEVICE_KEY)).toBe(false);
});

it('stays signed out when a refresh begun before sign-out finishes after it', async () => {
  const { auth, storage, manager } = setup(session('old'));
  let finishRefresh: (renewed: Session) => void = () => undefined;
  auth.refreshResult = () => new Promise((resolve) => (finishRefresh = resolve));
  await manager.load();

  const token = manager.refreshAccessToken();
  await manager.signOut();
  finishRefresh(session('renewed'));

  expect(await token).toBeNull();
  expect(manager.getState().status).toBe('signedOut');
  expect(storage.items.has(STORAGE_KEY)).toBe(false);
});

it('leaves a new sign-in alone when a refresh for the account before it is refused', async () => {
  const { auth, manager } = setup(session('old'));
  let refuseRefresh: (error: Error) => void = () => undefined;
  auth.refreshResult = () => new Promise((_, reject) => (refuseRefresh = reject));
  await manager.load();

  const token = manager.refreshAccessToken();
  await manager.signOut();
  await manager.signIn('a@b.co', 'password1');
  refuseRefresh(new AuthError('session_expired'));

  expect(await token).toBeNull();
  expect(manager.getState()).toMatchObject({ status: 'signedIn', session: { accessToken: 'signed-in' } });
});

it('revokes with a renewed token when the stored one has expired, since the server refuses an expired one', async () => {
  const { auth, manager } = setup(session('old', NOW_S - 10));
  auth.signOutResult = async () => undefined;
  await manager.load();

  await manager.signOut();
  await new Promise((resolve) => setTimeout(resolve, 0));

  expect(manager.getState().status).toBe('signedOut');
  expect(auth.revokedTokens).toEqual(['renewed']);
});

it('keeps what the device holds for an account through a sign-out, and removes it when the account is deleted', async () => {
  const { storage, manager } = setup(session('kept'));
  const mine = ACCOUNT_DATA.map((name) => accountKey(name, 'u1'));
  const someoneElses = accountKey(ACCOUNT_DATA[0], 'u2');
  [...mine, someoneElses].forEach((key) => storage.items.set(key, '["exercise-1"]'));
  await manager.load();

  await manager.signOut();
  expect(mine.every((key) => storage.items.has(key))).toBe(true);

  await manager.signIn('a@b.co', 'password1');
  await manager.signOut({ accountDeleted: true });
  expect(mine.some((key) => storage.items.has(key))).toBe(false);
  expect(storage.items.has(someoneElses)).toBe(true);
});
