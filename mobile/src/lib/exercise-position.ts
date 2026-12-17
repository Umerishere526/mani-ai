// ABOUTME: Where an exercise picks up when it is opened again: the point it was left at, unless they had barely begun
// ABOUTME: or were nearly done, and the positions kept on the device, read and written as one JSON map. Pure for tests.

/** Left earlier than this, it starts from the beginning. */
export const BARELY_BEGUN_SECONDS = 5;
/** Left this close to the end, it starts from the beginning. */
export const NEARLY_DONE_SECONDS = 10;

/** Where a recording `totalSeconds` long starts when it was left at `left` seconds, or never left (null). */
export function startingPoint(left: number | null, totalSeconds: number): number {
  if (left === null || left < BARELY_BEGUN_SECONDS || left > totalSeconds - NEARLY_DONE_SECONDS) return 0;
  return left;
}

export type Positions = Record<string, number>;

/** The positions kept on the device; anything unreadable is none. */
export function parsePositions(stored: string | null): Positions {
  try {
    const value = stored === null ? null : JSON.parse(stored);
    if (value === null || typeof value !== 'object' || Array.isArray(value)) return {};
    return Object.fromEntries(Object.entries(value).filter((entry): entry is [string, number] => typeof entry[1] === 'number'));
  } catch {
    return {};
  }
}

/** Where exercise `id` was left, or null. The id can come from a link into the app, so only a kept one counts. */
export function positionOf(positions: Positions, id: string): number | null {
  return Object.hasOwn(positions, id) ? positions[id] : null;
}

/** `positions` with exercise `id` left at `seconds`, or forgotten when `seconds` is null (it was finished). */
export function withPosition(positions: Positions, id: string, seconds: number | null): Positions {
  const { [id]: _previous, ...others } = positions;
  return seconds === null ? others : { ...others, [id]: seconds };
}
