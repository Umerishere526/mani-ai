// ABOUTME: Draws mani's spirit for one moment: a smooth dark centre that breathes in an eight-second rhythm, wrapped
// ABOUTME: in a soft layered halo that brightens at the centre's edge and fades outward. Nothing inside it moves.

import { Skia, TileMode, type SkCanvas } from '@shopify/react-native-skia';
import { breathPhase, spiritRadius } from './spirit-breath';

const MOSS = '71,102,78';

// Each halo layer: how far it reaches against the centre's radius, and how strong it is at the centre's edge.
const HALO_LAYERS: [number, number][] = [
  [2.4, 0.14],
  [1.8, 0.26],
  [1.35, 0.55],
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
  const paint = Skia.Paint();

  // The halo: three soft layers, each reaching a little further and breathing with the centre, so its edge is never
  // a line. The voice lifts them a little.
  for (const [reachOf, strength] of HALO_LAYERS) {
    const reach = Math.min(r * (reachOf + 0.25 * breath), width * 0.5);
    const stops = [`rgba(${MOSS},${strength + level * 0.15})`, `rgba(${MOSS},${strength * 0.4})`, `rgba(${MOSS},0)`];
    paint.setShader(Skia.Shader.MakeTwoPointConicalGradient(centre, r * 0.92, centre, reach, colours(stops), [0, 0.4, 1], TileMode.Clamp));
    canvas.drawRect({ x: 0, y: 0, width, height: width }, paint);
  }

  // The dark centre: a smooth disc, a touch lighter at its heart, feathered into the halo at its rim.
  const heart = `rgb(${31 + 20 * level},${71 + 20 * level},${51 + 15 * level})`;
  const bodyStops = [heart, '#15352a', '#12301f', 'rgba(18,48,31,0)'];
  paint.setShader(Skia.Shader.MakeRadialGradient(centre, r, colours(bodyStops), [0, 0.75, 0.94, 1], TileMode.Clamp));
  canvas.drawCircle(cx, cy, r, paint);
}
