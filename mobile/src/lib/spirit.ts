// ABOUTME: Draws mani's spirit for one moment: a smooth dark centre that breathes out to settle against its halo, and
// ABOUTME: a halo of many faint layers fading into one another, deep without rings, its brightness steady throughout.

import { Skia, TileMode, type SkCanvas } from '@shopify/react-native-skia';
import { spiritFullness, spiritRadius } from './spirit-breath';

const MOSS = '71,102,78';
const LAYER_COUNT = 9;

/** The halo's layers: how far each reaches past the centre, how strong it is, and how many seconds behind the breath
 * it follows, so the outer layers drift a moment after the centre and the halo feels deep rather than flat. */
const LAYERS = Array.from({ length: LAYER_COUNT }, (_, i) => ({ reach: 1.35 + i * 0.13, strength: 0.17 - i * 0.012, lag: 0.12 * i }));

/** One frame of the spirit. `seconds` places it in its breath; `calm` holds it still at its smallest. */
export interface SpiritFrame {
  width: number;
  seconds: number;
  calm: boolean;
}

export function drawSpirit(canvas: SkCanvas, { width, seconds, calm }: SpiritFrame) {
  'worklet';
  const cx = width / 2;
  const cy = width / 2;
  const centre = { x: cx, y: cy };
  const square = { x: 0, y: 0, width, height: width };
  const edge = width * 0.48;
  const paint = Skia.Paint();

  for (const { reach, strength, lag } of LAYERS) {
    const layerRadius = spiritRadius(width, calm ? 0 : spiritFullness(seconds - lag));
    const stops = [`rgba(${MOSS},${strength})`, `rgba(${MOSS},${strength * 0.6})`, `rgba(${MOSS},0)`].map((c) => Skia.Color(c));
    paint.setShader(
      Skia.Shader.MakeTwoPointConicalGradient(centre, layerRadius * 0.6, centre, Math.min(layerRadius * reach, edge), stops, [0, 0.35, 1], TileMode.Clamp),
    );
    canvas.drawRect(square, paint);
  }

  // The centre is a smooth dark green with no edge of its own: it melts into the halo.
  const r = spiritRadius(width, calm ? 0 : spiritFullness(seconds)) * 1.2;
  const body = ['#14362a', '#163a2b', 'rgba(22,58,43,0.75)', 'rgba(22,58,43,0)'].map((c) => Skia.Color(c));
  paint.setShader(Skia.Shader.MakeRadialGradient(centre, r, body, [0, 0.5, 0.75, 1], TileMode.Clamp));
  canvas.drawCircle(cx, cy, r, paint);
}
