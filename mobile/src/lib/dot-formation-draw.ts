// ABOUTME: Draws one frame of a dot formation with Skia: every dot a small flat disc in its shade of the topic's
// ABOUTME: colour, no glow, on the UI thread.

import { Skia, type SkCanvas } from '@shopify/react-native-skia';
import { dotRadius, formationDots, type FormationType } from './dot-formations';
import { dotColour, type Rgb } from './dot-shades';

export interface FormationFrame {
  type: FormationType;
  size: number;
  /** How far into its motion the formation is. */
  seconds: number;
  /** The topic's colour. */
  base: Rgb;
  /** 0 while the ombré moves, 1 once settled into the four resting shades. */
  rest: number;
}

export function drawDotFormation(canvas: SkCanvas, { type, size, seconds, base, rest }: FormationFrame) {
  'worklet';
  const radius = dotRadius(size);
  const paint = Skia.Paint();
  paint.setAntiAlias(true);
  const colour = new Float32Array([0, 0, 0, 1]);
  // Smaller dots first, so the near side of the sphere draws over its far side.
  const dots = formationDots(type, size, seconds).sort((p, q) => p.scale - q.scale);
  for (const dot of dots) {
    if (dot.scale <= 0) continue;
    const [r, g, b] = dotColour(base, dot.shade, rest);
    colour[0] = r / 255;
    colour[1] = g / 255;
    colour[2] = b / 255;
    paint.setColor(colour);
    canvas.drawCircle(dot.x, dot.y, radius * dot.scale, paint);
  }
}
