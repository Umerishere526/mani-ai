// ABOUTME: Loads started early, at launch, for a screen that shows later: the screen takes the load already under way
// ABOUTME: instead of starting its own, so its data is there when it opens. Each early load is taken once.

const started = new Map<string, Promise<unknown>>();

/** Starts `load` under `key` unless it is already under way. */
export function loadEarly<T>(key: string, load: () => Promise<T>): void {
  if (!started.has(key)) started.set(key, load());
}

/** The load started early under `key`, taken so a retry loads afresh; `load` itself when none was started. */
export function earlyOr<T>(key: string, load: () => Promise<T>): Promise<T> {
  const early = started.get(key) as Promise<T> | undefined;
  started.delete(key);
  return early ?? load();
}
