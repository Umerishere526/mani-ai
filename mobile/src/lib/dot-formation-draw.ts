// ABOUTME: Draws one frame of a dot formation with Skia: small flat discs (Movement's points joined into thin lines) in
// ABOUTME: the type's dot colour or the topic's shades while it moves, and the topic's shades at rest, on the UI thread.

import { PaintStyle, StrokeCap, Skia, type SkCanvas, type SkPaint } from '@shopify/react-native-skia';
import { WAVE_POINTS, dotRadius, formationDots, type Dot, type FormationType } from './dot-formations';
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

/** Movement's points, WAVE_POINTS to a line, each line a thin stroke whose colour and strength change along it. */
function drawLines(canvas: SkCanvas, paint: SkPaint, dots: Dot[], radius: number, tint: (dot: Dot, alpha: number) => void) {
  'worklet';
  paint.setStyle(PaintStyle.Stroke);
  paint.setStrokeWidth(radius);
  paint.setStrokeCap(StrokeCap.Round);
  for (let start = 0; start < dots.length; start += WAVE_POINTS) {
    for (let i = start; i < start + WAVE_POINTS - 1; i++) {
      const from = dots[i];
      const to = dots[i + 1];
      const strength = (from.scale + to.scale) / 2;
      if (strength <= 0) continue;
      tint(from, strength);
      canvas.drawLine(from.x, from.y, to.x, to.y, paint);
    }
  }
}

export function drawDotFormation(canvas: SkCanvas, { type, size, seconds, built, variant, moving, gradient, rest }: FormationFrame) {
  'worklet';
  const radius = dotRadius(size);
  const paint = Skia.Paint();
  paint.setAntiAlias(true);
  const colour = new Float32Array([0, 0, 0, 1]);
  const tint = (dot: Dot, alpha: number) => {
    const own = dot.tone === undefined ? moving : toneColour(gradient, dot.tone);
    const [r, g, b] = dotColour(own, gradient, dot.shade, rest);
    colour[0] = r / 255;
    colour[1] = g / 255;
    colour[2] = b / 255;
    colour[3] = alpha;
    paint.setColor(colour);
  };
  const dots = formationDots(type, size, seconds, built, variant);

  if (type === 'movement') {
    drawLines(canvas, paint, dots, radius, tint);
    return;
  }
  // Smaller dots first, so the near side of the sphere draws over its far side.
  dots.sort((p, q) => p.scale - q.scale);
  for (const dot of dots) {
    if (dot.scale <= 0) continue;
    tint(dot, 1);
    canvas.drawCircle(dot.x, dot.y, radius * dot.scale, paint);
  }
}
