// ABOUTME: The breathing screen's timing, as the client set it: the ring fills over one minute, and the screen
// ABOUTME: moves on to Meet mani three seconds after it is full.

/** How long the ring takes to fill. */
export const BREATH_DURATION_MS = 60_000;
/** How long the full ring stays on screen before the next screen. */
export const COMPLETE_HOLD_MS = 3_000;
/** When the screen moves on, counted from when the ring starts filling. */
export const ADVANCE_AT_MS = BREATH_DURATION_MS + COMPLETE_HOLD_MS;

/** How full the ring is after `elapsedMs`, 0 to 1. */
export function progressAt(elapsedMs: number): number {
  return Math.min(1, Math.max(0, elapsedMs / BREATH_DURATION_MS));
}

/** The whole-number percentage the ring shows after `elapsedMs`. */
export function percentAt(elapsedMs: number): number {
  return Math.round(progressAt(elapsedMs) * 100);
}
