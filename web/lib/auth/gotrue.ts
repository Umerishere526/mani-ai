// ABOUTME: Supabase Auth (GoTrue) over HTTP from the server: password sign-in, refresh, user lookup, sign-out.
// ABOUTME: Server-only; the secret key and the tokens never reach the browser.

export interface AuthSession {
  accessToken: string;
  refreshToken: string;
}

export interface AuthUser {
  id: string;
  email: string | null;
  appMetadata: Record<string, unknown>;
}

interface TokenResponse {
  access_token?: string;
  refresh_token?: string;
}

interface UserResponse {
  id?: string;
  email?: string | null;
  app_metadata?: Record<string, unknown> | null;
}

// GoTrue answers a wrong email or password, and a spent refresh token, with 400.
const REJECTED_STATUS = 400;

function authUrl(path: string): string {
  const base = process.env.SUPABASE_URL;
  if (!base) throw new Error("SUPABASE_URL is not set");
  return `${base.replace(/\/$/, "")}/auth/v1${path}`;
}

// The auth server limits sign-ins and refreshes by address, and every call here comes from this server's. It counts
// them against the visitor's own address only when that is sent with a secret key (Supabase's IP address forwarding).
function authHeaders(credentials: { accessToken?: string; visitorIp?: string | null }): HeadersInit {
  const secretKey = process.env.SUPABASE_SECRET_KEY;
  if (!secretKey) throw new Error("SUPABASE_SECRET_KEY is not set");
  return {
    apikey: secretKey,
    "Content-Type": "application/json",
    ...(credentials.accessToken ? { Authorization: `Bearer ${credentials.accessToken}` } : {}),
    ...(credentials.visitorIp ? { "Sb-Forwarded-For": credentials.visitorIp } : {}),
  };
}

/** The visitor's address as the host reports it: Vercel sets x-forwarded-for itself and drops any the visitor sent.
 * Null where no host sets it, as in development. */
export function visitorIp(headers: Headers): string | null {
  return headers.get("x-forwarded-for")?.split(",")[0]?.trim() || null;
}

/** A session, null when GoTrue refuses the credentials, or a thrown error when it cannot answer. */
async function requestSession(grantType: string, body: object, ip: string | null): Promise<AuthSession | null> {
  const response = await fetch(authUrl(`/token?grant_type=${grantType}`), {
    method: "POST",
    headers: authHeaders({ visitorIp: ip }),
    body: JSON.stringify(body),
    cache: "no-store",
  });
  if (response.status === REJECTED_STATUS) return null;
  if (!response.ok) throw new Error(`auth server answered ${response.status}`);
  const data = (await response.json()) as TokenResponse;
  if (!data?.access_token || !data?.refresh_token) throw new Error("auth server returned no tokens");
  return { accessToken: data.access_token, refreshToken: data.refresh_token };
}

export function signInWithPassword(email: string, password: string, ip: string | null): Promise<AuthSession | null> {
  return requestSession("password", { email, password }, ip);
}

export function refreshSession(refreshToken: string, ip: string | null): Promise<AuthSession | null> {
  return requestSession("refresh_token", { refresh_token: refreshToken }, ip);
}

/** The user a token belongs to, verified by the auth server, or null when the token is not valid. */
export async function getUser(accessToken: string): Promise<AuthUser | null> {
  const response = await fetch(authUrl("/user"), { headers: authHeaders({ accessToken }), cache: "no-store" });
  if (response.status === 401 || response.status === 403) return null;
  if (!response.ok) throw new Error(`auth server answered ${response.status}`);
  const data = (await response.json()) as UserResponse;
  if (!data?.id) return null;
  return { id: data.id, email: data.email ?? null, appMetadata: data.app_metadata ?? {} };
}

/** Revokes the refresh tokens behind an access token. Signing out locally does not wait on it succeeding. */
export async function signOut(accessToken: string): Promise<void> {
  await fetch(authUrl("/logout"), { method: "POST", headers: authHeaders({ accessToken }), cache: "no-store" });
}
