// ABOUTME: The breathing screen's timing: the ring fills over ten seconds, one short line fades in inside the full ring,
// ABOUTME: and the screen moves on to the next one soon after, as Manasa asked (2026-12-12).

/** How long the ring takes to fill: ten seconds, as Lolly asked after the focus group found forty too long (2026-12-12). */
export const BREATH_DURATION_MS = 10_000;
/** How long the closing line takes to fade in once the ring is full. */
export const LINE_ARRIVE_MS = 600;
/** How long the full ring stays on screen before the next screen: long enough to read the closing line, short enough
 * that the ring leads straight on (Manasa, 2026-12-12). */
export const COMPLETE_HOLD_MS = 2_200;
/** How long the ring and its line take to fade out at the end of the hold, so the next screen arrives on plain green
 * instead of over them. */
export const LEAVE_MS = 600;
