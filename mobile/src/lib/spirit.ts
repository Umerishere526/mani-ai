// ABOUTME: Draws mani's spirit for one moment: a dark centre, the screen's own green, breathing out to settle against
// ABOUTME: a steady emerald halo whose layers fade into one another, so it has depth without rings.

import { Skia, TileMode, type SkCanvas } from '@shopify/react-native-skia';
import { GLOW_STOPS, glowProfile } from './spirit-breath';

/** The halo's emerald, sampled from the approved orb recording. */
const GLOW = '62,132,99';
const POSITIONS = Array.from({ length: GLOW_STOPS + 1 }, (_, k) => k / GLOW_STOPS);

/** One frame of the spirit. `seconds` places it in its breath; `calm` holds it still at its smallest. */
export interface SpiritFrame {
  width: number;
  seconds: number;
  calm: boolean;
}

export function drawSpirit(canvas: SkCanvas, { width, seconds, calm }: SpiritFrame) {
  'worklet';
  const colours = glowProfile(calm ? 0 : seconds).map((strength) => Skia.Color(`rgba(${GLOW},${strength})`));
  const paint = Skia.Paint();
  paint.setShader(Skia.Shader.MakeRadialGradient({ x: width / 2, y: width / 2 }, width / 2, colours, POSITIONS, TileMode.Clamp));
  canvas.drawRect({ x: 0, y: 0, width, height: width }, paint);
}
