// ABOUTME: Home's Daily Practice: one of the exercises featured on Home, the next of them each calendar day in the
// ABOUTME: person's own time zone, so someone coming back on another day sees another practice (Manasa, 2026-12-15).

const DAY_MS = 24 * 60 * 60 * 1000;

/** The featured exercise for the local calendar day of `today`, or null when none is featured. */
export function dailyPractice<T>(featured: readonly T[], today: Date): T | null {
  if (featured.length === 0) return null;
  // Days since the epoch, counted on the local calendar so the practice changes at the person's midnight.
  const day = Math.floor(Date.UTC(today.getFullYear(), today.getMonth(), today.getDate()) / DAY_MS);
  return featured[day % featured.length] ?? null;
}
