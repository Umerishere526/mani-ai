// ABOUTME: The arithmetic of the breath: the dot formations' even eight-second cycle, and the spirit's breath, which
// ABOUTME: fills, rests when full, empties and rests when small. Pure so the drawings can be held to it in tests.

/** Seconds for one in-and-out breath of the dot formations. */
export const BREATH_SECONDS = 8;

/** The dot formations' breath: 0 at the end of an out-breath, 1 at the top of an in-breath, eased so it never snaps. */
export function breathPhase(seconds: number): number {
  'worklet';
  return (1 - Math.cos((2 * Math.PI * seconds) / BREATH_SECONDS)) / 2;
}

/** The spirit's breath, in seconds: in, a short rest when full, out, a short rest when small. */
export const SPIRIT_BREATH = { in: 3.6, full: 0.8, out: 3.6, empty: 0.8 } as const;
export const SPIRIT_BREATH_SECONDS = SPIRIT_BREATH.in + SPIRIT_BREATH.full + SPIRIT_BREATH.out + SPIRIT_BREATH.empty;
/** The centre at the end of an out-breath, against its full size: far enough to see the breath at a glance. */
const SMALLEST = 0.66;
const FULL_OF_WIDTH = 0.3;

function ease(x: number): number {
  'worklet';
  return (1 - Math.cos(Math.PI * x)) / 2;
}

/** How full the spirit's centre is, 0 to 1, `seconds` into its breathing. */
export function spiritFullness(seconds: number): number {
  'worklet';
  const t = ((seconds % SPIRIT_BREATH_SECONDS) + SPIRIT_BREATH_SECONDS) % SPIRIT_BREATH_SECONDS;
  const { in: inhale, full, out } = SPIRIT_BREATH;
  if (t < inhale) return ease(t / inhale);
  if (t < inhale + full) return 1;
  if (t < inhale + full + out) return 1 - ease((t - inhale - full) / out);
  return 0;
}

/** The centre's radius on a canvas `width` wide when it is this full. */
export function spiritRadius(width: number, fullness: number): number {
  'worklet';
  return width * FULL_OF_WIDTH * (SMALLEST + (1 - SMALLEST) * fullness);
}
