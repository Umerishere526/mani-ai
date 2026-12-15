// ABOUTME: Draws one frame of a dot formation with Skia: small flat discs (Movement's points as continuous lines) in
// ABOUTME: the type's dot colour or the topic's shades while it moves, and the topic's shades at rest, on the UI thread.

import { PaintStyle, StrokeCap, StrokeJoin, Skia, TileMode, type SkCanvas, type SkPaint } from '@shopify/react-native-skia';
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

/** Movement's points, WAVE_POINTS to a line, each line one unbroken stroke whose colour and strength change along it
 * through a gradient, as Manasa's reference draws them: stroked piece by piece, the rounded ends overlapped where the
 * pieces met and showed as dots inside the lines (Manasa, 2026-12-15). */
function drawLines(canvas: SkCanvas, paint: SkPaint, dots: Dot[], radius: number, colourOf: (dot: Dot) => Float32Array) {
  'worklet';
  paint.setStyle(PaintStyle.Stroke);
  paint.setStrokeWidth(radius);
  paint.setStrokeCap(StrokeCap.Round);
  paint.setStrokeJoin(StrokeJoin.Round);
  for (let start = 0; start < dots.length; start += WAVE_POINTS) {
    const line = dots.slice(start, start + WAVE_POINTS);
    if (line.every((dot) => dot.scale <= 0)) continue;
    const builder = Skia.PathBuilder.Make();
    line.forEach((dot, i) => (i === 0 ? builder.moveTo(dot.x, dot.y) : builder.lineTo(dot.x, dot.y)));
    const first = line[0];
    const last = line[line.length - 1];
    const span = last.x - first.x;
    paint.setShader(Skia.Shader.MakeLinearGradient(
      { x: first.x, y: 0 },
      { x: last.x, y: 0 },
      line.map(colourOf),
      line.map((dot) => (dot.x - first.x) / span),
      TileMode.Clamp,
    ));
    canvas.drawPath(builder.detach(), paint);
  }
  paint.setShader(null);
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

  if (type === 'movement') {
    drawLines(canvas, paint, dots, radius, (dot) => {
      const own = dot.tone === undefined ? moving : toneColour(gradient, dot.tone);
      const [r, g, b] = dotColour(own, gradient, dot.shade, rest);
      return Skia.Color(new Float32Array([r / 255, g / 255, b / 255, Math.max(0, Math.min(1, dot.scale))]));
    });
    return;
  }
  // Smaller dots first, so larger ones draw over them where they meet.
  dots.sort((p, q) => p.scale - q.scale);
  for (const dot of dots) {
    if (dot.scale <= 0) continue;
    tint(dot);
    canvas.drawCircle(dot.x, dot.y, radius * dot.scale, paint);
  }
}
