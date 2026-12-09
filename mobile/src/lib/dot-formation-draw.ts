// ABOUTME: Draws one frame of a dot formation with Skia: every dot a small flat disc in the type's dot colour, or
// ABOUTME: its completion shade at rest, no glow, on the UI thread.

import { Skia, type SkCanvas } from '@shopify/react-native-skia';
import { dotRadius, formationDots, type FormationType } from './dot-formations';
import { dotColour, type Rgb } from './dot-shades';

export interface FormationFrame {
  type: FormationType;
  size: number;
  /** How far into its motion the formation is. */
  seconds: number;
  /** How long since it started building; fully formed from FORMED_SECONDS on. */
  built: number;
  /** The dot colour while the formation moves. */
  moving: Rgb;
  /** The four shades it settles into, lightest first. */
  completion: Rgb[];
  /** 0 while it moves, 1 once settled into the four resting shades. */
  rest: number;
}

export function drawDotFormation(canvas: SkCanvas, { type, size, seconds, built, moving, completion, rest }: FormationFrame) {
  'worklet';
  const radius = dotRadius(size);
  const paint = Skia.Paint();
  paint.setAntiAlias(true);
  const colour = new Float32Array([0, 0, 0, 1]);
  // Smaller dots first, so the near side of the sphere draws over its far side.
  const dots = formationDots(type, size, seconds, built).sort((p, q) => p.scale - q.scale);
  for (const dot of dots) {
    if (dot.scale <= 0) continue;
    const [r, g, b] = dotColour(moving, completion, dot.shade, rest);
    colour[0] = r / 255;
    colour[1] = g / 255;
    colour[2] = b / 255;
    paint.setColor(colour);
    canvas.drawCircle(dot.x, dot.y, radius * dot.scale, paint);
  }
}
