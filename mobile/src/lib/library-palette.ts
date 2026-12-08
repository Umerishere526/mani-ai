// ABOUTME: A topic screen's monochromatic palette from its Library Home colour: a darker background and one distinct,
// ABOUTME: progressively lighter capsule shade per exercise (Phase 2 lookbook, Individual Library Topic Screens).

const BACKGROUND_DROP = 0.06;
const CAPSULE_SPAN = 0.14;
const CAPSULE_STEP_MIN = 0.02;

/** Topics whose capsules leave the topic's hue: Stress reads olive, so the list stands apart from the other greens. */
const HUE_SHIFT: Record<string, { hue: number; saturation: number }> = { Stress: { hue: -22, saturation: 0.8 } };

export interface TopicPalette {
  background: string;
  capsules: string[];
}

type Hsl = { h: number; s: number; l: number };

/** "r, g, b" as the tokens hold a topic's colour, to hue, saturation and lightness in 0..1 (hue in degrees). */
export function parseRgb(rgb: string): Hsl {
  const [r = 0, g = 0, b = 0] = rgb.split(',').map((part) => Number(part.trim()) / 255);
  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  const l = (max + min) / 2;
  if (max === min) return { h: 0, s: 0, l };
  const d = max - min;
  const s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
  let h: number;
  if (max === r) h = ((g - b) / d + (g < b ? 6 : 0)) * 60;
  else if (max === g) h = ((b - r) / d + 2) * 60;
  else h = ((r - g) / d + 4) * 60;
  return { h, s, l };
}

function channel(p: number, q: number, t: number): number {
  const u = ((t % 1) + 1) % 1;
  if (u < 1 / 6) return p + (q - p) * 6 * u;
  if (u < 1 / 2) return q;
  if (u < 2 / 3) return p + (q - p) * (2 / 3 - u) * 6;
  return p;
}

export function toHex({ h, s, l }: Hsl): string {
  const q = l < 0.5 ? l * (1 + s) : l + s - l * s;
  const p = 2 * l - q;
  const hue = (((h % 360) + 360) % 360) / 360;
  return (
    '#' +
    [channel(p, q, hue + 1 / 3), channel(p, q, hue), channel(p, q, hue - 1 / 3)]
      .map((value) => Math.round(Math.max(0, Math.min(1, value)) * 255).toString(16).padStart(2, '0'))
      .join('')
      .toUpperCase()
  );
}

/** `count` distinct colours, the first the base, each one a little lighter than the last. */
export function shades(rgb: string, count: number, shift = { hue: 0, saturation: 1 }): string[] {
  const base = parseRgb(rgb);
  const step = count > 1 ? Math.max(CAPSULE_STEP_MIN, CAPSULE_SPAN / (count - 1)) : 0;
  return Array.from({ length: count }, (_, index) =>
    toHex({ h: base.h + shift.hue, s: base.s * shift.saturation, l: Math.min(1, base.l + index * step) }),
  );
}

export function topicPalette(topicId: string, rgb: string, count: number): TopicPalette {
  const base = parseRgb(rgb);
  return {
    background: toHex({ ...base, l: Math.max(0, base.l - BACKGROUND_DROP) }),
    capsules: shades(rgb, count, HUE_SHIFT[topicId] ?? { hue: 0, saturation: 1 }),
  };
}
