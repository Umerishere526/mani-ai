// ABOUTME: The arithmetic of the breath: the dot formations' even eight-second cycle, and the spirit's breath and the
// ABOUTME: halo it shapes. Pure so the drawings can be held to it in tests.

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

// Where the dark centre's edge sits, as a share of the spirit's radius, when it is emptiest and fullest.
const EMPTY = 0.2;
const FULL = 0.36;
// The steady outer glow, and the layers that follow the centre's edge, each a moment behind the one before it: where
// each sits and how wide it is, as shares of the radius, and how much light it adds.
const OUTER = { at: 0.58, width: 0.2, weight: 1 };
const FOLLOWERS = [0, 1, 2, 3, 4].map((i) => ({ gap: 0.07 + i * 0.045, width: 0.1 + i * 0.025, weight: 0.45, lag: 0.15 * i }));
/** The halo's brightest point, held through the whole breath so the spirit's brightness never pulses. */
export const GLOW_PEAK = 0.36;
/** How many evenly spaced points, centre to edge, the glow is described at. */
export const GLOW_STOPS = 48;

/** The halo's strength, 0 to GLOW_PEAK, at GLOW_STOPS + 1 evenly spaced points from the spirit's centre to its edge,
 * `seconds` into its breathing: dark in the middle, brightest just past the centre's edge, fading out to nothing. */
export function glowProfile(seconds: number): number[] {
  'worklet';
  const layers = [OUTER];
  for (const f of FOLLOWERS) {
    layers.push({ at: EMPTY + (FULL - EMPTY) * spiritFullness(seconds - f.lag) + f.gap, width: f.width, weight: f.weight });
  }
  const profile: number[] = [];
  for (let k = 0; k <= GLOW_STOPS; k++) {
    const x = k / GLOW_STOPS;
    let light = 0;
    for (const l of layers) light += l.weight * Math.exp(-(((x - l.at) / l.width) ** 2));
    profile.push(light);
  }
  const scale = GLOW_PEAK / Math.max(...profile);
  return profile.map((light, k) => light * scale * (1 - (k / GLOW_STOPS) ** 8));
}
