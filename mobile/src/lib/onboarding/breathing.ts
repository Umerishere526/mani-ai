// ABOUTME: The breathing screen's timing: the ring fills over ten seconds, "How are you feeling now?" fades in over the
// ABOUTME: full ring, and three seconds after the ring is full the screen moves on to Meet mani, as Manasa asked.

/** How long the ring takes to fill: ten seconds, as Lolly asked after the focus group found forty too long (2026-12-12). */
export const BREATH_DURATION_MS = 10_000;
/** How long the question and the 100% take to fade in once the ring is full. */
export const QUESTION_ARRIVE_MS = 1_000;
/** How long the full ring stays on screen before the next screen: three seconds (design call and lookbook, screen 2). */
export const COMPLETE_HOLD_MS = 3_000;
/** How long the ring, the question and the 100% take to fade out at the end of the hold, so Meet mani arrives on plain
 * green instead of over them. */
export const LEAVE_MS = 600;
