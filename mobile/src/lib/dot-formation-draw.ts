// ABOUTME: Draws one frame of a dot formation with Skia: small flat discs in the type's dot colour or the topic's shades
// ABOUTME: while it moves, and the topic's shades at rest, on the UI thread.

import { Skia, type SkCanvas } from '@shopify/react-native-skia';
import { dotRadius, formationDots, type Dot, type FormationType } from './dot-formations';
import { dotColour, toneColour, type Rgb } from './dot-shades';

export interface FormationFrame {
  type: FormationType;
  size: number;
  /** How far into its motion the formation is. */
  seconds: number;
  /** How long since it started building; fully formed from FORMED_SECONDS on. */
  built: number;
  /** Its place among the exercises of its type in a topic. */
  variant: number;
  /** The dot colour while the formation moves, for dots that take no shade of the topic. */
  moving: Rgb;
  /** The topic's four shades, lightest first: dots take them while they move and settle into them at rest. */
  gradient: Rgb[];
  /** 0 while it moves, 1 once settled into the four resting shades. */
  rest: number;
}

export function drawDotFormation(canvas: SkCanvas, { type, size, seconds, built, variant, moving, gradient, rest }: FormationFrame) {
  'worklet';
  const radius = dotRadius(size);
  const paint = Skia.Paint();
  paint.setAntiAlias(true);
  const colour = new Float32Array([0, 0, 0, 1]);
  const tint = (dot: Dot) => {
    const own = dot.tone === undefined ? moving : toneColour(gradient, dot.tone);
    const [r, g, b] = dotColour(own, gradient, dot.shade, rest);
    colour[0] = r / 255;
    colour[1] = g / 255;
    colour[2] = b / 255;
    paint.setColor(colour);
  };
  const dots = formationDots(type, size, seconds, built, variant);
  // Smaller dots first, so larger ones draw over them where they meet.
  dots.sort((p, q) => p.scale - q.scale);
  for (const dot of dots) {
    if (dot.scale <= 0) continue;
    tint(dot);
    canvas.drawCircle(dot.x, dot.y, radius * dot.scale, paint);
  }
}
