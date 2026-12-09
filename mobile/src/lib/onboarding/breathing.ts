// ABOUTME: The breathing screen's timing: the ring fills over one minute, "How are you feeling now?" fades in over the
// ABOUTME: full ring, and the screen moves on to Meet mani once the question has been on screen long enough to read.

/** How long the ring takes to fill. */
export const BREATH_DURATION_MS = 60_000;
/** How long the question and the 100% take to fade in once the ring is full. */
export const QUESTION_ARRIVE_MS = 1_500;
/** How long the question stays fully shown, so it can be read before the screen moves on. */
export const QUESTION_READ_MS = 5_000;
/** How long the full ring stays on screen before the next screen: the question's fade-in and then its reading time. */
export const COMPLETE_HOLD_MS = QUESTION_ARRIVE_MS + QUESTION_READ_MS;