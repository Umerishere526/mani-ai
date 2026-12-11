// ABOUTME: Draws one frame of a dot formation with Skia: small, softened flat discs (Movement's points joined into thin
// ABOUTME: lines) in the type's dot colour, or its completion shades at rest, no glow, on the UI thread.

import { PaintStyle, Skia, type SkCanvas, type SkPaint } from '@shopify/react-native-skia';
import { WAVE_POINTS, dotRadius, formationDots, type Dot, type FormationType } from './dot-formations';
import { dotColour, type Rgb } from './dot-shades';

/** How opaque a dot is drawn, so the formation sits lightly on its colour. */
const DOT_ALPHA = 0.75;

export interface FormationFrame {
  type: FormationType;
  size: number;
  /** How far into its motion the formation is. */
  seconds: number;
  /** How long since it started building; fully formed from FORMED_SECONDS on. */
  built: number;
  /** Its place among the exercises of its type in a topic. */
  variant: number;
  /** The dot colour while the formation moves. */
  moving: Rgb;
  /** The four shades it settles into, lightest first. */
  completion: Rgb[];
  /** 0 while it moves, 1 once settled into the four resting shades. */
  rest: number;
}

/** Movement's points, WAVE_POINTS to a line, each line a thin stroke that fades in as it comes in. */
function drawLines(canvas: SkCanvas, paint: SkPaint, dots: Dot[], radius: number, tint: (dot: Dot, alpha: number) => void) {
  'worklet';
  paint.setStyle(PaintStyle.Stroke);
  paint.setStrokeWidth(radius);
  for (let start = 0; start < dots.length; start += WAVE_POINTS) {
    const first = dots[start];
    if (first.scale <= 0) continue;
    const path = Skia.PathBuilder.Make();
    path.moveTo(first.x, first.y);
    for (let i = start + 1; i < start + WAVE_POINTS; i++) path.lineTo(dots[i].x, dots[i].y);
    tint(first, DOT_ALPHA * first.scale);
    canvas.drawPath(path.build(), paint);
  }
}

export function drawDotFormation(canvas: SkCanvas, { type, size, seconds, built, variant, moving, completion, rest }: FormationFrame) {
  'worklet';
  const radius = dotRadius(size);
  const paint = Skia.Paint();
  paint.setAntiAlias(true);
  const colour = new Float32Array([0, 0, 0, DOT_ALPHA]);
  const tint = (dot: Dot, alpha: number) => {
    const [r, g, b] = dotColour(moving, completion, dot.shade, rest);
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
    tint(dot, DOT_ALPHA);
    canvas.drawCircle(dot.x, dot.y, radius * dot.scale, paint);
  }
}
