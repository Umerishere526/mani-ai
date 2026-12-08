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

/** The radius of one dot, the same proportion of the formation at every size. */
export function dotRadius(size: number): number {
  'worklet';
  return Math.max(1, size * 0.011);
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

/** Breathing's circles from the centre out, against the reach, and how many dots each holds: a close-set centre
 * ring, a dotted ring round it, then sparser circles out to the edge. */
const BREATHING_RINGS: [number, number][] = [[0.11, 20], [0.24, 24], [0.4, 16], [0.55, 20], [0.7, 24], [0.85, 28], [1, 32]];

/** Concentric circles that expand and contract with an eight-second breath. */
function breathing(c: number, R: number, seconds: number): Dot[] {
  'worklet';
  const spread = 0.86 + 0.14 * breathPhase(seconds);
  const dots: Dot[] = [];
  BREATHING_RINGS.forEach(([reach, count], ring) => {
    const r = R * reach * spread;
    const offset = ring % 2 === 1 ? Math.PI / count : 0;
    for (let i = 0; i < count; i++) {
      const a = (TAU * i) / count + offset;
      dots.push({ x: c + r * Math.cos(a), y: c + r * Math.sin(a), shade: ring / (BREATHING_RINGS.length - 1), scale: 1 });
    }
  });
  return dots;
}

/** A soft square grid whose dots drift a little while the grid holds. */
function meditation(c: number, R: number, seconds: number): Dot[] {
  'worklet';
  const n = 11;
  const step = (2 * R) / (n - 1);
  const drift = step * 0.16;
  const dots: Dot[] = [];
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < n; j++) {
      dots.push({
        x: c - R + i * step + drift * Math.sin(seconds * 0.6 + i * 0.9 + j * 0.4),
        y: c - R + j * step + drift * Math.cos(seconds * 0.5 + j * 0.9 - i * 0.3),
        shade: (i + j) / (2 * (n - 1)),
        scale: 1,
      });
    }
  }
  return dots;
}

/** A sphere of dots turning slowly about a tilted axis; the far side is darker and smaller. */
function visualization(c: number, R: number, seconds: number): Dot[] {
  'worklet';
  const n = 200;
  const golden = Math.PI * (3 - Math.sqrt(5));
  const turn = (TAU * seconds) / 40;
  const tilt = 0.4;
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

/** Circles converging on a dotted centre ring: each ring of dots drifts inward and comes round again from the edge. */
function insight(c: number, R: number, seconds: number): Dot[] {
  'worklet';
  const spokes = 24;
  const rings = 5;
  const centre = 28;
  const dots: Dot[] = [];
  for (let i = 0; i < centre; i++) {
    const a = (TAU * i) / centre;
    dots.push({ x: c + R * 0.27 * Math.cos(a), y: c + R * 0.27 * Math.sin(a), shade: 0, scale: 1 });
  }
  for (let ring = 0; ring < rings; ring++) {
    const progress = fraction((ring + 0.5) / rings - seconds / 12);
    const r = R * (0.4 + 0.6 * progress);
    const offset = ring % 2 === 1 ? Math.PI / spokes : 0;
    for (let s = 0; s < spokes; s++) {
      const a = (TAU * s) / spokes + offset;
      dots.push({ x: c + r * Math.cos(a), y: c + r * Math.sin(a), shade: progress, scale: endsFade(progress) });
    }
  }
  return dots;
}

/** How long after it starts building every formation is fully formed; one shown already formed is built this long. */
export const FORMED_SECONDS = 8;
/** Stories: how long the spiral takes to draw itself from the centre out, and the share of it there from the start. */
const SPIRAL_DRAW_SECONDS = 6;
const SPIRAL_SEED = 0.04;
/** Stories: the spiral's turns, and where its outer end lies (just past the bottom, towards the left). */
const SPIRAL_TURNS = 2.6;
const SPIRAL_END = Math.PI * 0.6;
/** Movement: the pause before each further line of the wave comes in. */
const LINE_SECONDS = 1;
/** Movement: its parallel lines, the dots along each, and the gap between lines against the reach. */
const WAVE_LINES = 6;
const WAVE_DOTS = 22;
const WAVE_GAP = 0.15;

/** `value` held between 0 and 1. */
function clamp01(value: number): number {
  'worklet';
  return Math.min(1, Math.max(0, value));
}

/** A fixed spiral, evenly dotted along its length, that draws itself from the centre outward as it is built, then
 * turns slowly against its winding so its dots seem to unfold outward; it never grows, shrinks or moves in and out. */
function stories(c: number, R: number, seconds: number, built: number): Dot[] {
  'worklet';
  const n = 120;
  const drawn = Math.min(1, SPIRAL_SEED + built / SPIRAL_DRAW_SECONDS) * n;
  const turn = -(TAU * seconds) / 60;
  const dots: Dot[] = [];
  for (let i = 0; i < n; i++) {
    const s = Math.sqrt((i + 1) / n);
    const a = SPIRAL_END - TAU * SPIRAL_TURNS * (1 - s) + turn;
    dots.push({ x: c + R * s * Math.cos(a), y: c + R * s * Math.sin(a), shade: s, scale: clamp01((drawn - i) / 3) });
  }
  return dots;
}

/** Parallel lines of dots across the square, coming in one after another as it is built, with a wave rolling along
 * them that carries every dot well up and down. */
function movement(c: number, R: number, seconds: number, built: number): Dot[] {
  'worklet';
  const dots: Dot[] = [];
  for (let line = 0; line < WAVE_LINES; line++) {
    const offset = (line - (WAVE_LINES - 1) / 2) * R * WAVE_GAP;
    const scale = clamp01((built - (line - 1) * LINE_SECONDS) / LINE_SECONDS);
    for (let i = 0; i < WAVE_DOTS; i++) {
      const across = i / (WAVE_DOTS - 1);
      const wave = R * 0.4 * Math.cos(Math.PI * across - (TAU * seconds) / 7);
      dots.push({ x: c - R + 2 * R * across, y: c + offset + wave, shade: line / (WAVE_LINES - 1), scale });
    }
  }
  return dots;
}

/** Every dot of the formation, `seconds` into its motion and `built` seconds after it started building (fully formed
 * from FORMED_SECONDS on), inside a `size` square. */
export function formationDots(type: FormationType, size: number, seconds: number, built = FORMED_SECONDS): Dot[] {
  'worklet';
  const c = size / 2;
  const R = size * REACH;
  switch (type) {
    case 'breathing':
      return breathing(c, R, seconds);
    case 'meditation':
      return meditation(c, R, seconds);
    case 'visualization':
      return visualization(c, R, seconds);
    case 'insight':
      return insight(c, R, seconds);
    case 'stories':
      return stories(c, R, seconds, built);
    case 'movement':
      return movement(c, R, seconds, built);
  }
}
