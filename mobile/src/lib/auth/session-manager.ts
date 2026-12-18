// ABOUTME: Holds the signed-in session: restores it from the device's protected store, renews the access token before it expires (one refresh
// ABOUTME: at a time), remembers whether an account has signed in on this device, and notifies subscribers on every change.

import { ACCOUNT_DATA, accountKey } from './account-keys';
import { AuthError, type AuthService, type Session } from './session';

export const STORAGE_KEY = 'mani.session';
/** Where plain storage may still hold a session. Plain storage is copied into backups, so one found there is moved
 * to the protected store. */
export const PLAIN_STORAGE_SESSION_KEY = '@mani/session';
/** Set once an account has signed in on this device, so a signed-out person returning to it is offered Log in first. */
export const ACCOUNT_ON_DEVICE_KEY = '@mani/account-on-device';
// Renew this long before expiry, so a token never expires mid-request.
const REFRESH_MARGIN_SECONDS = 60;

export interface KeyValueStorage {
  getItem(key: string): Promise<string | null>;
  setItem(key: string, value: string): Promise<void>;
  removeItem(key: string): Promise<void>;
}

export type SessionState =
  | { status: 'loading'; session: null }
  | { status: 'signedOut'; session: null; /** An account has signed in on this device before. */ returning: boolean }
  | { status: 'signedIn'; session: Session };

export type SignUpResult = 'signedIn' | 'confirmEmail';

export function createSessionManager({
  auth,
  secrets,
  storage,
  now = () => Date.now(),
}: {
  auth: AuthService;
  /** Holds the session and nothing else. */
  secrets: KeyValueStorage;
  storage: KeyValueStorage;
  now?: () => number;
}) {
  let state: SessionState = { status: 'loading', session: null };
  let loading: Promise<void> | null = null;
  let refreshing: Promise<string | null> | null = null;
  const listeners = new Set<() => void>();
  // One change to the held session at a time, so a check of who is signed in still holds when its write lands: a
  // sign-out never runs in the middle of a renewed session being stored.
  let changing: Promise<unknown> = Promise.resolve();

  function oneAtATime<T>(change: () => Promise<T>): Promise<T> {
    const changed = changing.then(change);
    changing = changed.catch(() => undefined);
    return changed;
  }

  function setState(next: SessionState) {
    state = next;
    listeners.forEach((listener) => listener());
  }

  /** What the device holds under a name alone, kept before anything was kept per account, goes to the account now
   * signed in. The copy under the name alone is then removed, so only the first account to sign in receives it. */
  async function claimDeviceData(userId: string) {
    const claim = async (name: string) => {
      const kept = await storage.getItem(name);
      if (kept === null) return;
      const own = accountKey(name, userId);
      if ((await storage.getItem(own)) === null) await storage.setItem(own, kept);
      await storage.removeItem(name);
    };
    await Promise.all(ACCOUNT_DATA.map(claim)).catch(() => undefined);
  }

  async function keep(session: Session) {
    await claimDeviceData(session.user.id);
    // The mark first: a session with no mark is taken for one a reinstall left behind (see load).
    await storage.setItem(ACCOUNT_ON_DEVICE_KEY, '1');
    await secrets.setItem(STORAGE_KEY, JSON.stringify(session));
    setState({ status: 'signedIn', session });
  }

  async function forget({ accountDeleted = false }: { accountDeleted?: boolean } = {}) {
    const userId = state.session?.user?.id;
    await secrets.removeItem(STORAGE_KEY);
    if (accountDeleted) {
      await storage.removeItem(ACCOUNT_ON_DEVICE_KEY);
      // What the device kept for the account goes with it. A sign-out keeps it, under a key only that account reads.
      if (userId) await Promise.all(ACCOUNT_DATA.map((name) => storage.removeItem(accountKey(name, userId))));
    }
    setState({ status: 'signedOut', session: null, returning: !accountDeleted });
  }

  async function refresh(): Promise<string | null> {
    const current = state.session;
    if (!current) return null;
    try {
      const renewed = await auth.refresh(current.refreshToken);
      return await oneAtATime(async () => {
        // A sign-out, or another sign-in, while the request was away: the answer is for a session no longer held.
        if (state.session !== current) return null;
        await keep(renewed);
        return renewed.accessToken;
      });
    } catch (error) {
      // Offline is not a verdict on the session: keep it and let the next call try again.
      if (error instanceof AuthError && error.code === 'network') return null;
      await oneAtATime(async () => {
        if (state.session === current) await forget();
      });
      return null;
    }
  }

  /** Ends the session on the server. It refuses an expired access token, so one past its time is renewed first. */
  async function revoke(session: Session) {
    const expired = session.expiresAt - now() / 1000 <= REFRESH_MARGIN_SECONDS;
    await auth.signOut(expired ? (await auth.refresh(session.refreshToken)).accessToken : session.accessToken);
  }

  function refreshAccessToken(): Promise<string | null> {
    refreshing ??= refresh().finally(() => {
      refreshing = null;
    });
    return refreshing;
  }

  /** A session plain storage holds goes to the protected store, marked as this device's, so the person stays signed
   * in. The plain copy goes only once the protected store holds a session, so a store that cannot be written on this
   * launch (a phone not yet unlocked since it started) costs nobody their session: the next launch moves it. */
  async function moveFromPlainStorage() {
    const plain = await storage.getItem(PLAIN_STORAGE_SESSION_KEY);
    if (!plain) return;
    // A session already in the protected store is the later one: they signed in after a launch that could not move it.
    if ((await secrets.getItem(STORAGE_KEY)) === null) {
      await storage.setItem(ACCOUNT_ON_DEVICE_KEY, '1');
      await secrets.setItem(STORAGE_KEY, plain);
    }
    await storage.removeItem(PLAIN_STORAGE_SESSION_KEY);
  }

  function parseStored(stored: string | null): Session | null {
    if (!stored) return null;
    try {
      return JSON.parse(stored) as Session;
    } catch {
      return null;
    }
  }

  return {
    getState: () => state,
    subscribe(listener: () => void) {
      listeners.add(listener);
      return () => listeners.delete(listener);
    },
    load(): Promise<void> {
      loading ??= (async () => {
        await moveFromPlainStorage().catch(() => undefined);
        const returning = (await storage.getItem(ACCOUNT_ON_DEVICE_KEY).catch(() => null)) !== null;
        const session = parseStored(await secrets.getItem(STORAGE_KEY).catch(() => null));
        if (session && returning) {
          await claimDeviceData(session.user.id);
          setState({ status: 'signedIn', session });
          return;
        }
        // iOS keeps the protected store when the app is deleted, and plain storage goes with it. A session with no
        // mark beside it is from before a reinstall: deleting the app signs the account out.
        if (session) await secrets.removeItem(STORAGE_KEY).catch(() => undefined);
        setState({ status: 'signedOut', session: null, returning });
      })();
      return loading;
    },
    async signIn(email: string, password: string) {
      const session = await auth.signIn(email, password);
      await oneAtATime(() => keep(session));
    },
    async signUp(email: string, password: string): Promise<SignUpResult> {
      const session = await auth.signUp(email, password);
      if (!session) return 'confirmEmail';
      await oneAtATime(() => keep(session));
      return 'signedIn';
    },
    /** `accountDeleted` forgets that the account was ever here, so the next person starts as someone new. */
    async signOut({ accountDeleted = false }: { accountDeleted?: boolean } = {}) {
      // The session held once its turn comes: a renewal stored just before is the one the server now knows.
      const session = await oneAtATime(async () => {
        const held = state.session;
        await forget({ accountDeleted });
        return held;
      });
      // Revoking the refresh token is best effort and goes on after this device has forgotten the session, so signing
      // out never waits on the network.
      if (session) revoke(session).catch(() => undefined);
    },
    refreshAccessToken,
    async getAccessToken(): Promise<string | null> {
      const session = state.session;
      if (!session) return null;
      if (session.expiresAt - now() / 1000 > REFRESH_MARGIN_SECONDS) return session.accessToken;
      return (await refreshAccessToken()) ?? state.session?.accessToken ?? null;
    },
  };
}

export type SessionManager = ReturnType<typeof createSessionManager>;
