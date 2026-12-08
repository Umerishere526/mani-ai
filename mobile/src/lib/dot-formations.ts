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
  /** 0 is the lightest shade of the ombré, 1 the darkest. */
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

/** Concentric circles that expand and contract with an eight-second breath. */
function breathing(c: number, R: number, seconds: number): Dot[] {
  'worklet';
  const spread = 0.86 + 0.14 * breathPhase(seconds);
  const dots: Dot[] = [];
  for (let ring = 0; ring <= 6; ring++) {
    const count = ring === 0 ? 6 : 8 * ring;
    const r = R * (ring === 0 ? 0.08 : ring / 6) * spread;
    const offset = ring % 2 === 1 ? Math.PI / count : 0;
    for (let i = 0; i < count; i++) {
      const a = (TAU * i) / count + offset;
      dots.push({ x: c + r * Math.cos(a), y: c + r * Math.sin(a), shade: ring / 6, scale: 1 });
    }
  }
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
  const rings = 6;
  const dots: Dot[] = [];
  for (let i = 0; i < 12; i++) {
    const a = (TAU * i) / 12;
    dots.push({ x: c + R * 0.14 * Math.cos(a), y: c + R * 0.14 * Math.sin(a), shade: 0, scale: 1 });
  }
  for (let ring = 0; ring < rings; ring++) {
    const progress = fraction((ring + 0.5) / rings - seconds / 12);
    const r = R * (0.24 + 0.76 * progress);
    const offset = ring % 2 === 1 ? Math.PI / spokes : 0;
    for (let s = 0; s < spokes; s++) {
      const a = (TAU * s) / spokes + offset;
      dots.push({ x: c + r * Math.cos(a), y: c + r * Math.sin(a), shade: progress, scale: endsFade(progress) });
    }
  }
  return dots;
}

/** A spiral whose dots travel outward along it, each coming round again from the centre; the spiral itself holds. */
function stories(c: number, R: number, seconds: number): Dot[] {
  'worklet';
  const n = 120;
  const turns = 3;
  const dots: Dot[] = [];
  for (let i = 0; i < n; i++) {
    const progress = fraction(i / n + seconds / 30);
    const s = Math.sqrt(progress);
    const a = TAU * turns * s - Math.PI / 2;
    dots.push({ x: c + R * s * Math.cos(a), y: c + R * s * Math.sin(a), shade: s, scale: endsFade(progress) });
  }
  return dots;
}

/** Lines of dots twisting across the square as a ribbon, with a wave running along them. */
function movement(c: number, R: number, seconds: number): Dot[] {
  'worklet';
  const rows = 7;
  const cols = 26;
  const dots: Dot[] = [];
  for (let row = 0; row < rows; row++) {
    const offset = ((row - 3) / 3) * R * 0.5;
    for (let i = 0; i < cols; i++) {
      const across = i / (cols - 1);
      const wave = R * 0.2 * Math.sin(TAU * across - (TAU * seconds) / 6 - row * 0.25);
      dots.push({ x: c - R + 2 * R * across, y: c + offset * Math.cos(Math.PI * across) + wave, shade: row / (rows - 1), scale: 1 });
    }
  }
  return dots;
}

/** Every dot of the formation, `seconds` into its motion, inside a `size` square. */
export function formationDots(type: FormationType, size: number, seconds: number): Dot[] {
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
      return stories(c, R, seconds);
    case 'movement':
      return movement(c, R, seconds);
  }
}
