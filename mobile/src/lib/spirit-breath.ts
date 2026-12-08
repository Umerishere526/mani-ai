// ABOUTME: The arithmetic of the spirit's breath: where an eight-second cycle stands and how big the centre is at
// ABOUTME: that point. Pure so the drawing can be held to it in tests.

/** Seconds for one in-and-out breath. */
export const BREATH_SECONDS = 8;
/** The centre at the end of an out-breath, against its full size. */
const SMALLEST = 0.78;
const FULL_OF_WIDTH = 0.34;

/** How far the breath has filled: 0 at the end of an out-breath, 1 at the top of an in-breath, eased so it never snaps. */
export function breathPhase(seconds: number): number {
  'worklet';
  return (1 - Math.cos((2 * Math.PI * seconds) / BREATH_SECONDS)) / 2;
}

/** The centre's radius for a canvas `width` wide, at this point of the breath, lifted a little by the voice. */
export function spiritRadius(width: number, breath: number, level: number): number {
  'worklet';
  return width * FULL_OF_WIDTH * (SMALLEST + (1 - SMALLEST) * breath) * (1 + level * 0.06);
}
