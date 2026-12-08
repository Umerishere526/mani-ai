// ABOUTME: Draws mani's spirit for one moment: a smooth dark centre with a soft light at its heart, breathing in an
// ABOUTME: eight-second rhythm inside three soft halo rings that each breathe on a slightly delayed phase.

import { Skia, TileMode, type SkCanvas } from '@shopify/react-native-skia';
import { BREATH_SECONDS, breathPhase, spiritRadius } from './spirit-breath';

const MOSS = '71,102,78';

// Each halo ring: where it sits against the centre's radius, its half-width, its strength, and how far behind the
// centre's breath it runs, so the layers stay apart as the centre grows.
const RINGS: [number, number, number, number][] = [
  [1.22, 0.22, 0.5, 0],
  [1.55, 0.28, 0.26, 0.35],
  [1.9, 0.32, 0.13, 0.7],
];

function colours(stops: string[]) {
  'worklet';
  return stops.map((c) => Skia.Color(c));
}

/**
 * One frame of the spirit. `seconds` places it in its breath, `level` is how loud the voice is (0 to 0.6), and `calm`
 * holds the breath at its smallest.
 */
export interface SpiritFrame {
  width: number;
  seconds: number;
  level: number;
  calm: boolean;
}

export function drawSpirit(canvas: SkCanvas, { width, seconds, level, calm }: SpiritFrame) {
  'worklet';
  const breath = calm ? 0 : breathPhase(seconds);
  const cx = width / 2;
  const cy = width / 2;
  const r = spiritRadius(width, breath, level);
  const centre = { x: cx, y: cy };
  const square = { x: 0, y: 0, width, height: width };
  const paint = Skia.Paint();
  const clear = `rgba(${MOSS},0)`;

  for (const [at, halfOf, strength, lag] of RINGS) {
    const ringBreath = calm ? 0 : breathPhase(seconds - lag * BREATH_SECONDS);
    const ringRadius = r * (at + 0.12 * ringBreath);
    const half = r * halfOf;
    const outer = Math.min(ringRadius + half, width * 0.47);
    const stops = [clear, `rgba(${MOSS},${strength + level * 0.12})`, clear];
    paint.setShader(Skia.Shader.MakeTwoPointConicalGradient(centre, Math.max(0, ringRadius - half), centre, outer, colours(stops), [0, 0.5, 1], TileMode.Clamp));
    canvas.drawRect(square, paint);
  }

  // The edge glow: brightest right at the centre's rim, so the dark disc reads against the halo.
  paint.setShader(Skia.Shader.MakeTwoPointConicalGradient(centre, r * 0.9, centre, r * 1.25, colours([`rgba(${MOSS},${0.6 + level * 0.2})`, clear]), [0, 1], TileMode.Clamp));
  canvas.drawRect(square, paint);

  // The dark centre: a smooth disc with a soft light at its heart, feathered at its rim.
  const heart = `rgb(${46 + 10 * breath + 20 * level},${92 + 10 * breath + 20 * level},${66 + 8 * breath + 15 * level})`;
  paint.setShader(Skia.Shader.MakeRadialGradient(centre, r, colours([heart, '#1b4030', '#14322a', 'rgba(20,50,42,0)']), [0, 0.55, 0.9, 1], TileMode.Clamp));
  canvas.drawCircle(cx, cy, r, paint);
}
