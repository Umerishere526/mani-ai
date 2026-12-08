// ABOUTME: The colours a dot formation is drawn in: the exercise type's dot colour while it moves, settling into the
// ABOUTME: topic's four monochromatic completion shades at rest. Pure so tests can hold it.

export type Rgb = [number, number, number];

/** How many shades the formation settles into at rest (Phase 2 lookbook, "Dot Formation: Completion State"). */
export const RESTING_SHADES = 4;

/** A "#RRGGBB" colour as numbers; any alpha digits after the six are ignored. */
export function parseHex(hex: string): Rgb {
  const channel = (start: number) => {
    const value = parseInt(hex.slice(start, start + 2), 16);
    return Number.isNaN(value) ? 0 : value;
  };
  return [channel(1), channel(3), channel(5)];
}

function mix(from: Rgb, to: Rgb, amount: number): Rgb {
  'worklet';
  return [
    from[0] + (to[0] - from[0]) * amount,
    from[1] + (to[1] - from[1]) * amount,
    from[2] + (to[2] - from[2]) * amount,
  ];
}

/** Which of the four resting shades, lightest first, a dot at `shade` (0 lightest, 1 darkest) settles into. */
export function restingShade(shade: number): number {
  'worklet';
  return Math.min(RESTING_SHADES - 1, Math.max(0, Math.floor(shade * RESTING_SHADES)));
}

/** A dot's colour: `moving` while the formation moves, crossing to its resting shade as `rest` goes from 0 to 1. */
export function dotColour(moving: Rgb, completion: Rgb[], shade: number, rest: number): Rgb {
  'worklet';
  if (rest <= 0) return moving;
  const settled = completion[restingShade(shade)] ?? moving;
  if (rest >= 1) return settled;
  return mix(moving, settled, rest);
}
