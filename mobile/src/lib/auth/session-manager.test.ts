// ABOUTME: Tests the session lifecycle against a scripted fake AuthService and an in-memory storage: restore, renewal
// ABOUTME: before expiry, sign-out on a dead session, offline, and whether a signed-out person is returning to this device.

import { ACCOUNT_DATA, accountKey, FAVORITE_EXERCISES } from './account-keys';
import { AuthError, type AuthService, type Session } from './session';
import {
  ACCOUNT_ON_DEVICE_KEY,
  createSessionManager,
  PLAIN_STORAGE_SESSION_KEY,
  STORAGE_KEY,
  type KeyValueStorage,
} from './session-manager';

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
  const secrets = new MemoryStorage();
  if (stored) {
    secrets.items.set(STORAGE_KEY, typeof stored === 'string' ? stored : JSON.stringify(stored));
    storage.items.set(ACCOUNT_ON_DEVICE_KEY, '1');
  }
  const manager = createSessionManager({ auth, secrets, storage, now: () => NOW_MS });
  return { auth, secrets, storage, manager };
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
  const { secrets, auth, manager } = setup(session('old', NOW_S + 30));
  await manager.load();

  const tokens = await Promise.all([manager.getAccessToken(), manager.getAccessToken()]);

  expect(tokens).toEqual(['renewed', 'renewed']);
  expect(auth.refreshCalls).toBe(1);
  expect(JSON.parse(secrets.items.get(STORAGE_KEY) ?? '{}').accessToken).toBe('renewed');
});

it('signs out when the auth service rejects the refresh token', async () => {
  const { secrets, auth, manager } = setup(session('old', NOW_S - 10));
  auth.refreshResult = async () => {
    throw new AuthError('session_expired');
  };
  await manager.load();

  expect(await manager.refreshAccessToken()).toBeNull();
  expect(manager.getState().status).toBe('signedOut');
  expect(secrets.items.has(STORAGE_KEY)).toBe(false);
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
  const { secrets, manager } = setup(session('kept'));
  await manager.load();

  await manager.signOut();

  expect(manager.getState().status).toBe('signedOut');
  expect(secrets.items.has(STORAGE_KEY)).toBe(false);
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

  const relaunched = createSessionManager({
    auth: new FakeAuth(),
    secrets: fresh.secrets,
    storage: fresh.storage,
    now: () => NOW_MS,
  });
  await relaunched.load();
  expect(relaunched.getState()).toMatchObject({ status: 'signedOut', returning: true });
});

it('moves a session found in plain storage to the protected store, and they stay signed in', async () => {
  const { secrets, storage, manager } = setup();
  storage.items.set(PLAIN_STORAGE_SESSION_KEY, JSON.stringify(session('in-a-backup')));

  await manager.load();

  expect(manager.getState()).toMatchObject({ status: 'signedIn', session: { accessToken: 'in-a-backup' } });
  expect(JSON.parse(secrets.items.get(STORAGE_KEY) ?? '{}').accessToken).toBe('in-a-backup');
  expect(storage.items.has(PLAIN_STORAGE_SESSION_KEY)).toBe(false);
});

it('keeps the session in plain storage when the protected store cannot take it, and moves it on a later launch', async () => {
  const { secrets, storage } = setup();
  storage.items.set(PLAIN_STORAGE_SESSION_KEY, JSON.stringify(session('in-a-backup')));
  const locked: KeyValueStorage = {
    getItem: () => Promise.reject(new Error('locked')),
    setItem: () => Promise.reject(new Error('locked')),
    removeItem: () => Promise.reject(new Error('locked')),
  };
  await createSessionManager({ auth: new FakeAuth(), secrets: locked, storage, now: () => NOW_MS }).load();
  expect(storage.items.has(PLAIN_STORAGE_SESSION_KEY)).toBe(true);

  const relaunched = createSessionManager({ auth: new FakeAuth(), secrets, storage, now: () => NOW_MS });
  await relaunched.load();

  expect(relaunched.getState()).toMatchObject({ status: 'signedIn', session: { accessToken: 'in-a-backup' } });
  expect(storage.items.has(PLAIN_STORAGE_SESSION_KEY)).toBe(false);
});

it('keeps the later session when plain storage still holds an earlier one', async () => {
  const { storage, manager } = setup(session('signed-in-since'));
  storage.items.set(PLAIN_STORAGE_SESSION_KEY, JSON.stringify(session('in-a-backup')));

  await manager.load();

  expect(manager.getState()).toMatchObject({ status: 'signedIn', session: { accessToken: 'signed-in-since' } });
  expect(storage.items.has(PLAIN_STORAGE_SESSION_KEY)).toBe(false);
});

it('gives what the device kept under no account to the first account signed in, and to no later one', async () => {
  const { storage, manager } = setup(session('kept'));
  storage.items.set(FAVORITE_EXERCISES, '["e1"]');

  await manager.load();

  expect(storage.items.get(accountKey(FAVORITE_EXERCISES, 'u1'))).toBe('["e1"]');
  expect(storage.items.has(FAVORITE_EXERCISES)).toBe(false);
});

it('leaves what an account already keeps when the device also holds a copy under no account', async () => {
  const { storage, manager } = setup(session('kept'));
  storage.items.set(FAVORITE_EXERCISES, '["old"]');
  storage.items.set(accountKey(FAVORITE_EXERCISES, 'u1'), '["mine"]');

  await manager.load();

  expect(storage.items.get(accountKey(FAVORITE_EXERCISES, 'u1'))).toBe('["mine"]');
  expect(storage.items.has(FAVORITE_EXERCISES)).toBe(false);
});

it('keeps a new session in the protected store only', async () => {
  const { secrets, storage, manager } = setup();
  await manager.load();

  await manager.signIn('a@b.co', 'password1');

  expect(JSON.parse(secrets.items.get(STORAGE_KEY) ?? '{}').accessToken).toBe('signed-in');
  expect([...storage.items.values()].some((value) => value.includes('signed-in'))).toBe(false);
});

it('signs out a session the protected store kept through a reinstall of the app', async () => {
  const { secrets, storage, manager } = setup(session('kept'));
  storage.items.clear();

  await manager.load();

  expect(manager.getState()).toMatchObject({ status: 'signedOut', returning: false });
  expect(secrets.items.has(STORAGE_KEY)).toBe(false);
});

it('forgets the account on this device when it is deleted, so the next person starts as someone new', async () => {
  const { storage, manager } = setup(session('kept'));
  await manager.load();

  await manager.signOut({ accountDeleted: true });

  expect(manager.getState()).toMatchObject({ status: 'signedOut', returning: false });
  expect(storage.items.has(ACCOUNT_ON_DEVICE_KEY)).toBe(false);
});

it('stays signed out when a refresh begun before sign-out finishes after it', async () => {
  const { secrets, auth, manager } = setup(session('old'));
  let finishRefresh: (renewed: Session) => void = () => undefined;
  auth.refreshResult = () => new Promise((resolve) => (finishRefresh = resolve));
  await manager.load();

  const token = manager.refreshAccessToken();
  await manager.signOut();
  finishRefresh(session('renewed'));

  expect(await token).toBeNull();
  expect(manager.getState().status).toBe('signedOut');
  expect(secrets.items.has(STORAGE_KEY)).toBe(false);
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

it('stays signed out when they sign out while a renewed session is being stored', async () => {
  const { secrets, storage, auth, manager } = setup(session('old'));
  auth.signOutResult = async () => undefined;
  await manager.load();
  let finishStoring: () => void = () => undefined;
  const setItem = storage.setItem.bind(storage);
  storage.setItem = async (key, value) => {
    await new Promise<void>((resolve) => (finishStoring = resolve));
    return setItem(key, value);
  };

  const token = manager.refreshAccessToken();
  await new Promise((resolve) => setTimeout(resolve, 0));
  const signedOut = manager.signOut();
  finishStoring();
  await Promise.all([token, signedOut]);
  await new Promise((resolve) => setTimeout(resolve, 0));

  expect(manager.getState().status).toBe('signedOut');
  expect(secrets.items.has(STORAGE_KEY)).toBe(false);
  expect(auth.revokedTokens).toEqual(['renewed']);
});
