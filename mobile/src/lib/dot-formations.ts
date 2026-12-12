// ABOUTME: The geometry of the six exercise-type dot formations (Phase 2 lookbook, Exercise Types): where every dot
// ABOUTME: of a formation sits at a moment of its motion, in a square of a given size. Pure so tests can hold it.

import { breathPhase } from './spirit-breath';

export type FormationType = 'breathing' | 'meditation' | 'visualization' | 'insight' | 'stories' | 'movement';

export const FORMATION_TYPES: FormationType[] = ['breathing', 'meditation', 'visualization', 'insight', 'stories', 'movement'];

/** The formation for an exercise's type as the catalog names it ("Story" is the stories formation); an unknown or
 * missing type gets the breathing one. */
export function formationType(type: string | null): FormationType {
  const named = type?.trim().toLowerCase();
  if (named === 'story') return 'stories';
  return FORMATION_TYPES.find((formation) => formation === named) ?? 'breathing';
}

export interface Dot {
  x: number;
  y: number;
  /** Which completion shade the dot settles into at rest: 0 the lightest, 1 the darkest. */
  shade: number;
  /** Against the standard dot radius. */
  scale: number;
}

const TAU = Math.PI * 2;
/** The formation's reach from its centre, against the square's size. */
const REACH = 0.46;

/** The radius of one dot, the same proportion of the formation at every size: small and refined as the lookbook draws
 * them, and never so small that a formation is hard to see in its capsule (Lolly, 2026-12-12). */
export function dotRadius(size: number): number {
  'worklet';
  return Math.max(1.1, size * 0.013);
}

function fraction(value: number): number {
  'worklet';
  return value - Math.floor(value);
}

/** Fades a recycling dot in at the start of its run and out at the end, so it never pops. */
function endsFade(progress: number): number {
  'worklet';
  return Math.min(1, progress / 0.08, (1 - progress) / 0.08);
}

/** `value` held between 0 and 1. */
function clamp01(value: number): number {
  'worklet';
  return Math.min(1, Math.max(0, value));
}

/** How a formation differs from the others of its type in a topic, so no two of them look alike (Lolly, 2026-12-11):
 * each later one holds a fifth more dots (up to the fifth), starts turned further, and takes the next of its type's
 * three arrangements. */
interface Variation {
  density: number;
  turn: number;
  /** 0, 1 or 2: which of the type's arrangements it takes. */
  kind: number;
}

function variation(variant: number): Variation {
  'worklet';
  return { density: 1 + 0.2 * Math.min(variant, 4), turn: variant * 0.9, kind: variant % 3 };
}

function count(base: number, { density }: Variation): number {
  'worklet';
  return Math.round(base * density);
}

/** Breathing's circles from the centre out, against the reach, and how many dots each holds for the first of its
 * type: a close-set centre ring, then sparser circles out to the edge. */
const BREATHING_RINGS: [number, number][] = [[0.14, 10], [0.32, 14], [0.5, 16], [0.68, 18], [0.84, 20], [1, 24]];

/** Concentric circles that expand and contract with an eight-second breath: staggered rings, or the same number of
 * dots on every ring, each ring turned a little further so the dots run out in curved arms, or every other ring with
 * twice the dots. */
function breathing(c: number, R: number, seconds: number, v: Variation): Dot[] {
  'worklet';
  const spread = 0.86 + 0.14 * breathPhase(seconds);
  const dots: Dot[] = [];
  BREATHING_RINGS.forEach(([reach, base], ring) => {
    if (v.kind === 2 && ring % 2 === 1) return;
    const n = count(v.kind === 0 ? base : v.kind === 1 ? 16 : base * 2, v);
    const r = R * reach * spread;
    const offset = (v.kind === 1 ? ring * 0.35 : ring % 2 === 1 ? Math.PI / n : 0) + v.turn;
    for (let i = 0; i < n; i++) {
      const a = (TAU * i) / n + offset;
      dots.push({ x: c + r * Math.cos(a), y: c + r * Math.sin(a), shade: ring / (BREATHING_RINGS.length - 1), scale: 1 });
    }
  });
  return dots;
}

/** A soft grid whose dots drift slowly while the grid holds: a square, a square turned on its corner, or rows set half
 * a step apart that sit a little higher (Lolly: a second square "starts a little higher"). */
function meditation(c: number, R: number, seconds: number, v: Variation): Dot[] {
  'worklet';
  const n = count(7, v);
  const half = R * (v.kind === 0 ? 0.8 : 0.68);
  const lift = v.kind === 2 ? R * 0.15 : 0;
  const step = (2 * half) / (n - 1);
  const drift = step * 0.12;
  const corner = v.kind === 1 ? Math.PI / 4 : 0;
  const dots: Dot[] = [];
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < n; j++) {
      const across = -half + i * step + (v.kind === 2 && j % 2 === 1 ? step / 2 : 0) + drift * Math.sin(seconds * 0.3 + i * 0.9 + j * 0.4);
      const down = -half + j * step + drift * Math.cos(seconds * 0.25 + j * 0.9 - i * 0.3);
      dots.push({
        x: c + across * Math.cos(corner) - down * Math.sin(corner),
        y: c - lift + across * Math.sin(corner) + down * Math.cos(corner),
        shade: (i + j) / (2 * (n - 1)),
        scale: 1,
      });
    }
  }
  return dots;
}

/** A sphere of dots turning slowly about an axis tilted one of three ways; the far side is darker and smaller. */
function visualization(c: number, R: number, seconds: number, v: Variation): Dot[] {
  'worklet';
  const n = count(110, v);
  const golden = Math.PI * (3 - Math.sqrt(5));
  const turn = (TAU * seconds) / 60 + v.turn;
  const tilt = [0.4, 1.1, -0.6][v.kind];
  const dots: Dot[] = [];
  for (let i = 0; i < n; i++) {
    const y = 1 - (2 * (i + 0.5)) / n;
    const ring = Math.sqrt(1 - y * y);
    const a = golden * i + turn;
    const x = ring * Math.cos(a);
    const z = ring * Math.sin(a);
    const depth = (y * Math.sin(tilt) + z * Math.cos(tilt) + 1) / 2;
    dots.push({
      x: c + R * 0.92 * x,
      y: c + R * 0.92 * (y * Math.cos(tilt) - z * Math.sin(tilt)),
      shade: 1 - depth,
      scale: 0.55 + 0.45 * depth,
    });
  }
  return dots;
}

/** Circles converging on a dotted centre ring: each ring of dots drifts inward and comes round again from the edge.
 * The rays run straight, sweep round as they come in, or close on a wider centre ring. */
function insight(c: number, R: number, seconds: number, v: Variation): Dot[] {
  'worklet';
  const spokes = count(16, v);
  const rings = 4;
  const centre = count(18, v);
  const hub = v.kind === 2 ? 0.42 : 0.27;
  const dots: Dot[] = [];
  for (let i = 0; i < centre; i++) {
    const a = (TAU * i) / centre + v.turn;
    dots.push({ x: c + R * hub * Math.cos(a), y: c + R * hub * Math.sin(a), shade: 0, scale: 1 });
  }
  for (let ring = 0; ring < rings; ring++) {
    const progress = fraction((ring + 0.5) / rings - seconds / 18);
    const r = R * (hub + 0.13 + (0.87 - hub) * progress);
    const sweep = v.kind === 1 ? progress * 0.9 : 0;
    const offset = (ring % 2 === 1 ? Math.PI / spokes : 0) + v.turn + sweep;
    for (let s = 0; s < spokes; s++) {
      const a = (TAU * s) / spokes + offset;
      dots.push({ x: c + r * Math.cos(a), y: c + r * Math.sin(a), shade: progress, scale: endsFade(progress) });
    }
  }
  return dots;
}

/** How long after it starts building every formation is fully formed; one shown already formed is built this long. */
export const FORMED_SECONDS = 14;
/** Stories: how long the spiral takes to wind out from its single centre dot to its end. */
const SPIRAL_DRAW_SECONDS = 14;
/** Stories: the spiral's turns in each of its three arrangements, and where its outer end lies (just past the bottom,
 * towards the left). */
const SPIRAL_TURNS = [2.6, 3.4, 1.9];
const SPIRAL_END = Math.PI * 0.6;
/** Movement: the pause before each further line of the wave comes in, and how long the wave takes to rise once
 * every line is in. */
const LINE_SECONDS = 1.5;
const SWELL_SECONDS = 3;
/** Movement: the points along each line, and the gap between lines against the reach. */
export const WAVE_POINTS = 40;
const WAVE_GAP = 0.15;

/** A fixed spiral, evenly dotted along its length, that winds out from one dot at its centre as it is built, slowly
 * at first, then turns slowly against its winding; it never grows, shrinks or moves in and out. Its arrangements wind
 * more or fewer turns, one of them the other way round. */
function stories(c: number, R: number, seconds: number, built: number, v: Variation): Dot[] {
  'worklet';
  const n = count(80, v);
  const t = clamp01(built / SPIRAL_DRAW_SECONDS);
  const drawn = 1 + (n - 1) * t * t;
  const turn = -(TAU * seconds) / 90 + v.turn;
  const dots: Dot[] = [];
  for (let i = 0; i < n; i++) {
    const s = Math.sqrt((i + 1) / n);
    const a = SPIRAL_END - TAU * SPIRAL_TURNS[v.kind] * (1 - s) + turn;
    dots.push({ x: c + (v.kind === 1 ? -1 : 1) * R * s * Math.cos(a), y: c + R * s * Math.sin(a), shade: s, scale: clamp01(drawn - i) });
  }
  return dots;
}

/** Lines across the square, given as WAVE_POINTS points each, line after line, as Lolly's wave in the lookbook draws
 * them: spread apart at one side and gathered into a bundle at the other, each a little out of step with the next so
 * they cross. They come in one after another as it is built, then a wave rises and rolls along them together. Its
 * arrangements gather the lines at the other side, or roll the wave the other way. */
function movement(c: number, R: number, seconds: number, built: number, v: Variation): Dot[] {
  'worklet';
  const lines = count(5, v);
  const swell = clamp01((built - lines * LINE_SECONDS) / SWELL_SECONDS);
  const dots: Dot[] = [];
  for (let line = 0; line < lines; line++) {
    const place = line - (lines - 1) / 2;
    const scale = clamp01((built - (line - 1) * LINE_SECONDS) / LINE_SECONDS);
    for (let i = 0; i < WAVE_POINTS; i++) {
      const across = i / (WAVE_POINTS - 1);
      const offset = place * R * WAVE_GAP * (1.3 - 1.1 * across);
      const wave = R * 0.3 * swell * Math.cos(Math.PI * across - ((v.kind === 2 ? -TAU : TAU) * seconds) / 10 + v.turn + place * 0.3);
      dots.push({ x: c + (v.kind === 1 ? R : -R) * (1 - 2 * across), y: c + offset + wave, shade: line / (lines - 1), scale });
    }
  }
  return dots;
}

/** Every dot of the formation, `seconds` into its motion and `built` seconds after it started building (fully formed
 * from FORMED_SECONDS on), inside a `size` square; `variant` is its place among the exercises of its type in a topic. */
export function formationDots(type: FormationType, size: number, seconds: number, built = FORMED_SECONDS, variant = 0): Dot[] {
  'worklet';
  const c = size / 2;
  const R = size * REACH;
  const v = variation(variant);
  switch (type) {
    case 'breathing':
      return breathing(c, R, seconds, v);
    case 'meditation':
      return meditation(c, R, seconds, v);
    case 'visualization':
      return visualization(c, R, seconds, v);
    case 'insight':
      return insight(c, R, seconds, v);
    case 'stories':
      return stories(c, R, seconds, built, v);
    case 'movement':
      return movement(c, R, seconds, built, v);
  }
}
