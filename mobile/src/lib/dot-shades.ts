// ABOUTME: The colours a dot formation is drawn in: the type's dot colour or a place among the topic's four shades while
// ABOUTME: it moves, settling into those four shades at rest. Pure so tests can hold it.

export type Rgb = [number, number, number];

/** How many shades a topic's gradient holds, which the formation settles into at rest (Phase 2 lookbook, "Dot
 * Formation: Completion State"). */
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

/** The colour at `tone` among the gradient's shades, lightest 0: one of them, or between the two either side. */
export function toneColour(gradient: Rgb[], tone: number): Rgb {
  'worklet';
  const at = Math.min(gradient.length - 1, Math.max(0, tone));
  const below = Math.floor(at);
  const above = Math.min(gradient.length - 1, below + 1);
  return mix(gradient[below], gradient[above], at - below);
}

/** A dot's colour: `moving` while the formation moves, crossing to its resting shade as `rest` goes from 0 to 1. */
export function dotColour(moving: Rgb, gradient: Rgb[], shade: number, rest: number): Rgb {
  'worklet';
  if (rest <= 0) return moving;
  const settled = gradient[restingShade(shade)] ?? moving;
  if (rest >= 1) return settled;
  return mix(moving, settled, rest);
}
