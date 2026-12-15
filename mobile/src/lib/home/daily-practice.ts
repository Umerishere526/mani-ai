// ABOUTME: Home's Daily Practice: the rotation's exercises in order, the first on a person's first day and the next at
// ABOUTME: each of their local midnights, starting over after the last (Manasa, 2026-12-15).

const DAY_MS = 24 * 60 * 60 * 1000;

/** `date`'s local calendar day, counted from the epoch, so the count moves at the person's own midnight. */
export function localDay(date: Date): number {
  return Math.floor(Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) / DAY_MS);
}

/** The person's first day as kept on the device, or null when none is kept or it cannot be read. */
export function parseFirstDay(stored: string | null): number | null {
  const day = stored === null ? NaN : Number(stored);
  return Number.isInteger(day) ? day : null;
}

/** The rotation's exercise for the local calendar day of `today`, counted from `firstDay`; null when it is empty. */
export function dailyPractice<T>(rotation: readonly T[], today: Date, firstDay: number): T | null {
  if (rotation.length === 0) return null;
  const days = localDay(today) - firstDay;
  // Held within the rotation even if the clock is set back before the first day.
  return rotation[((days % rotation.length) + rotation.length) % rotation.length] ?? null;
}
