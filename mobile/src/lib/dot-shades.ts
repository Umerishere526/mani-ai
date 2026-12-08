// ABOUTME: The monochromatic shades a dot formation is drawn in: an ombré from a lighter to a darker tint of the
// ABOUTME: topic's colour while it moves, settling into four fixed shades at rest. Pure so tests can hold it.

export type Rgb = [number, number, number];

/** How many shades the formation settles into at rest (Phase 2 lookbook, "Dot Formation: Completion State"). */
export const RESTING_SHADES = 4;
const LIGHTEST_TOWARD_WHITE = 0.55;
const DARKEST_TOWARD_BLACK = 0.25;

/** The topic's colour as the tokens give it, "r, g, b", as numbers. */
export function parseRgb(rgb: string): Rgb {
  const [r, g, b] = rgb.split(',').map((part) => Number(part.trim()));
  return [r ?? 0, g ?? 0, b ?? 0];
}

function mix(from: Rgb, to: Rgb, amount: number): Rgb {
  'worklet';
  return [
    from[0] + (to[0] - from[0]) * amount,
    from[1] + (to[1] - from[1]) * amount,
    from[2] + (to[2] - from[2]) * amount,
  ];
}

/** The tint at `shade` along the ombré: 0 is the lightest, 1 the darkest. */
export function shadeOf(base: Rgb, shade: number): Rgb {
  'worklet';
  const lightest = mix(base, [255, 255, 255], LIGHTEST_TOWARD_WHITE);
  const darkest = mix(base, [0, 0, 0], DARKEST_TOWARD_BLACK);
  return mix(lightest, darkest, Math.min(1, Math.max(0, shade)));
}

/** The nearest of the four resting shades, as a point on the same ombré. */
export function restingShade(shade: number): number {
  'worklet';
  const step = Math.min(RESTING_SHADES - 1, Math.floor(shade * RESTING_SHADES));
  return step / (RESTING_SHADES - 1);
}

/** A dot's colour at `shade`, crossing from the ombré to the resting ladder as `rest` goes from 0 to 1. */
export function dotColour(base: Rgb, shade: number, rest: number): Rgb {
  'worklet';
  if (rest <= 0) return shadeOf(base, shade);
  const settled = shadeOf(base, restingShade(shade));
  if (rest >= 1) return settled;
  return mix(shadeOf(base, shade), settled, rest);
}
