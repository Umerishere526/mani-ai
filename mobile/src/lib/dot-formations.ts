// ABOUTME: The geometry of the six exercise-type dot formations (Phase 2 lookbook, Exercise Types): where every dot
// ABOUTME: of a formation sits at a moment of its motion, in a square of a given size. Pure so tests can hold it.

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
  /** Against the standard dot radius; for Movement's lines, how strongly the line is drawn at that point. */
  scale: number;
  /** Where its colour sits among the topic's four shades, 0 the lightest and 3 the darkest, between two of them while
   * it changes; without one it takes the type's dot colour. */
  tone?: number;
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
 * each later one starts turned further, the disc and the rays hold a fifth more dots (up to the fifth), and the rays
 * take the next of their three arrangements. */
interface Variation {
  density: number;
  turn: number;
  /** 0, 1 or 2: which of the type's arrangements it takes. */
  kind: number;
  /** Seconds its colour motion runs ahead of the first of its type, so their shades never move in step. */
  lead: number;
  /** Every other one of its type is drawn the other way up. */
  flipped: boolean;
}

function variation(variant: number): Variation {
  'worklet';
  return { density: 1 + 0.2 * Math.min(variant, 4), turn: variant * 0.9, kind: variant % 3, lead: variant * 7, flipped: variant % 2 === 1 };
}

function count(base: number, { density }: Variation): number {
  'worklet';
  return Math.round(base * density);
}

/** A smooth rise from 0 to 1 and back over every 2 of `value`. */
function ease(value: number): number {
  'worklet';
  return (1 - Math.cos(Math.PI * value)) / 2;
}

/** Breathing's rings from the centre out, as Manasa's motion reference draws them (2026-12-12): reach against the
 * formation's, dots on the ring, dot size against the standard dot, and which of the topic's four shades it keeps. */
const BREATHING_RINGS: [number, number, number, number][] = [
  [0.24, 25, 0.75, 2],
  [0.46, 34, 0.7, 3],
  [0.73, 36, 1, 1],
  [1, 43, 0.8, 0],
];
/** One breath of the rings: out over the first half, settling back over the second. */
const BREATHING_CYCLE_SECONDS = 18;

/** Concentric rings of dots, each in its own shade of the topic, that expand and settle together with the breath. */
function breathing(c: number, R: number, seconds: number, v: Variation): Dot[] {
  'worklet';
  const spread = 0.87 + 0.13 * ease((seconds % BREATHING_CYCLE_SECONDS) / (BREATHING_CYCLE_SECONDS / 2));
  const dots: Dot[] = [];
  BREATHING_RINGS.forEach(([reach, n, scale, tone], ring) => {
    const r = R * reach * spread;
    for (let i = 0; i < n; i++) {
      const a = (TAU * (i + (ring % 2) * 0.4)) / n + v.turn;
      dots.push({ x: c + r * Math.cos(a), y: c + r * Math.sin(a), shade: ring / (BREATHING_RINGS.length - 1), scale, tone });
    }
  });
  return dots;
}

/** Meditation's grid, as the lookbook draws it: columns and rows, and its half-width against the reach. */
const GRID_COLUMNS = 10;
const GRID_ROWS = 11;
const GRID_HALF = 0.8;
/** How long a change of shade takes to cross the grid and come back. */
const GRID_PASS_SECONDS = 34;
/** How strongly the passing shade lights the dots at its centre, as in Manasa's reference. */
const GRID_LIGHT = 0.82;
/** How wide the passing shade spreads across the grid: enough to see it plainly while it stays a soft sweep (Manasa,
 * 2026-12-15). */
const GRID_SPREAD = 0.045;

/** A grid of dots, larger towards its centre, fixed in place and size, in the topic's darkest shade, with its lightest
 * passing slowly across it and back (Manasa, 2026-12-12). */
function meditation(c: number, R: number, seconds: number, v: Variation): Dot[] {
  'worklet';
  const step = (2 * GRID_HALF * R) / (GRID_COLUMNS - 1);
  const left = c - GRID_HALF * R;
  const top = c - (step * (GRID_ROWS - 1)) / 2;
  const width = 2 * GRID_HALF * R;
  const peak = -0.1 + 1.2 * ease(((seconds + v.lead) % GRID_PASS_SECONDS) / (GRID_PASS_SECONDS / 2));
  const corner = Math.hypot(GRID_HALF * R, (step * (GRID_ROWS - 1)) / 2);
  const dots: Dot[] = [];
  for (let i = 0; i < GRID_COLUMNS; i++) {
    for (let j = 0; j < GRID_ROWS; j++) {
      const x = left + i * step;
      const y = top + j * step;
      const across = (x - left) / width + 0.16 * ((y - c) / width) - peak;
      const light = GRID_LIGHT * Math.exp(-(across * across) / GRID_SPREAD);
      dots.push({
        x,
        y,
        shade: (i + j) / (GRID_COLUMNS + GRID_ROWS - 2),
        scale: 0.45 + 0.55 * (1 - Math.hypot(x - c, y - c) / corner),
        // From the topic's darkest shade to its lightest where the pass is, the reach of her reference's dots from
        // their own green to near white (Manasa, 2026-12-15: the pass was too faint to see).
        tone: 3 - 3 * (light / GRID_LIGHT),
      });
    }
  }
  return dots;
}

/** Visualization: how long the sphere takes to turn once about its vertical axis, slowly enough that the dots stay
 * the focus (Manasa, 2026-12-16). */
const SPHERE_TURN_SECONDS = 150;
/** Visualization: how far, against its radius, and how slowly each dot drifts about its place, for a softer feel. */
const SPHERE_DRIFT = 0.012;
const SPHERE_DRIFT_SECONDS = 9;
/** How much smaller and darker a dot is on the far side of the sphere, so its turning reads. */
const FAR_SIDE_SCALE = 0.7;
const FAR_SIDE_DARKER = 0.6;

/** A repeatable value between 0 and 1 for `i`, so the scatter is the same on every frame and every phone. */
function scatter(i: number, salt: number): number {
  'worklet';
  return fraction(Math.sin(i * 12.9898 + salt * 78.233) * 43758.5453);
}

/** A round field of dots as Manasa's Visualization card draws it (2026-12-15): a sphere's dots seen through it,
 * irregularly spaced, gathering towards the rim and sparser inside, each a lighter or a darker shade of the topic. It
 * turns slowly left to right about its vertical axis, like a sphere rotating in place, the far side's dots smaller and
 * darker, while a slightly lighter shade passes across it, as on Meditation. */
function visualization(c: number, R: number, seconds: number, v: Variation): Dot[] {
  'worklet';
  const n = count(190, v);
  const golden = Math.PI * (3 - Math.sqrt(5));
  const turn = (TAU * seconds) / SPHERE_TURN_SECONDS - v.turn;
  const peak = -0.1 + 1.2 * ease(((seconds + v.lead) % GRID_PASS_SECONDS) / (GRID_PASS_SECONDS / 2));
  const dots: Dot[] = [];
  for (let i = 0; i < n; i++) {
    // A point on the sphere, by its height and its angle round the vertical axis, each nudged off the pattern so the
    // spacing is irregular; the angle falls as time goes on, so the near side moves left to right.
    const height = 1 - (2 * (i + 0.5)) / n;
    const ring = Math.min(1, Math.sqrt(1 - height * height) + (scatter(i, 1) - 0.5) * 0.05);
    const around = golden * i + (scatter(i, 2) - 0.5) * 0.3 - turn;
    const drift = (TAU * seconds) / SPHERE_DRIFT_SECONDS + TAU * scatter(i, 5);
    const x = c + R * (0.92 * ring * Math.cos(around) + SPHERE_DRIFT * Math.cos(drift));
    const y = c - R * (0.92 * height + SPHERE_DRIFT * Math.sin(drift * 0.8));
    // Towards the viewer, 1 on the near side and 0 on the far side.
    const near = (1 + Math.sin(around)) / 2;
    const across = (x - c + R) / (2 * R) + 0.16 * ((y - c) / (2 * R)) - peak;
    const light = Math.exp(-(across * across) / 0.026);
    const own = scatter(i, 3) < 0.5 ? 0.6 : 2.4;
    dots.push({
      x,
      y,
      shade: ring,
      scale: (0.75 + 0.15 * scatter(i, 4)) * (FAR_SIDE_SCALE + (1 - FAR_SIDE_SCALE) * near),
      tone: Math.min(3, Math.max(0, own - 1.1 * light + FAR_SIDE_DARKER * (1 - near))),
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

/** Stories: the spiral's dots, one every this many seconds of the spiral's winding, and how long each new one takes
 * to appear; then how long after the last dot the recolouring starts and how long each dot takes to change shade
 * (Manasa's motion reference, 2026-12-12). */
const STORY_DOT_SECONDS = 0.7;
const STORY_APPEAR_SECONDS = 0.44;
const STORY_PAUSE_SECONDS = 2;
/** Each colour fill moves through the spiral at the pace it formed (Manasa, 2026-12-16). */
const STORY_RECOLOUR_SECONDS = STORY_DOT_SECONDS;
/** Stories: the shades the spiral's dots take in turn, as indices into the topic's four, lightest 0: from the darkest
 * to the lightest (Manasa, 2026-12-16), then back through the earlier shades to the darkest and on again, until the
 * story ends (Manasa, 2026-12-17). */
const STORY_TONES = [3, 2, 1, 0, 1, 2];

/** The shade the spiral's dots are left in after `passes` fills. */
function storyTone(passes: number): number {
  'worklet';
  return STORY_TONES[passes % STORY_TONES.length];
}

interface SpiralPoint {
  /** Along the spiral, from its centre. */
  angle: number;
  /** From the centre, against the reach. */
  reach: number;
  scale: number;
}

/** The spiral in Manasa's reference: it winds out from near the centre, its dots evenly spaced along it and a little
 * larger the further out they sit. */
function spiralPoints(): SpiralPoint[] {
  const points: SpiralPoint[] = [];
  for (let theta = 0; theta < 14; ) {
    const distance = 5 + 8 * theta;
    points.push({ angle: theta - 0.36, reach: distance / 117, scale: (1.3 + 0.14 * theta) / 3.3 });
    theta += 9 / Math.hypot(distance, 8);
  }
  return points;
}

const SPIRAL = spiralPoints();

/** How far the finished spiral sits off the centre when turned by `turn`, as the middle of the box round it: the spiral
 * winds out further on one side, so drawn about its start it reads heavy on that side (Manasa, 2026-12-15). */
function spiralOffset(turn: number): [number, number] {
  'worklet';
  let left = Infinity;
  let right = -Infinity;
  let top = Infinity;
  let bottom = -Infinity;
  for (const { angle, reach } of SPIRAL) {
    const x = -reach * Math.cos(angle + turn);
    const y = reach * Math.sin(angle + turn);
    left = Math.min(left, x);
    right = Math.max(right, x);
    top = Math.min(top, y);
    bottom = Math.max(bottom, y);
  }
  return [(left + right) / 2, (top + bottom) / 2];
}
/** How long after it starts building every formation is fully formed: the Stories spiral's last dot is in place. One
 * shown already formed is built this long. */
export const FORMED_SECONDS = SPIRAL.length * STORY_DOT_SECONDS;

/** A spiral drawn from its centre outward, one dot at a time at its final place; then held at that size and angle
 * while its dots change shade one by one in the same order, darkest to lightest and back, until it ends. */
function stories(c: number, R: number, seconds: number, built: number, v: Variation): Dot[] {
  'worklet';
  const pass = SPIRAL.length * STORY_RECOLOUR_SECONDS;
  const recolourFrom = FORMED_SECONDS + STORY_PAUSE_SECONDS;
  // Centred on the finished spiral from its first dot, so it never shifts as it builds.
  const [offsetX, offsetY] = spiralOffset(v.turn);
  return SPIRAL.map(({ angle, reach, scale }, i) => {
    const appeared = clamp01((built - i * STORY_DOT_SECONDS) / STORY_APPEAR_SECONDS);
    const age = seconds + v.lead - recolourFrom - i * STORY_RECOLOUR_SECONDS;
    const passes = age < 0 ? 0 : 1 + Math.floor(age / pass);
    // Each pass fills the dot from the shade the last one left it in with the next, and the dot keeps it.
    const from = storyTone(Math.max(0, passes - 1));
    const to = storyTone(passes);
    const turning = passes === 0 ? 0 : ease(Math.min(1, (age % pass) / STORY_RECOLOUR_SECONDS));
    const a = angle + v.turn;
    return {
      x: c + R * (-reach * Math.cos(a) - offsetX),
      y: c + R * (reach * Math.sin(a) - offsetY),
      shade: reach,
      scale: scale * appeared,
      tone: passes === 0 ? storyTone(0) : from + (to - from) * turning,
    };
  });
}

/** Movement: the lines, the pause before each further one comes in and how long it takes to appear; when the light
 * starts along them and how long it takes to cross (Manasa's motion reference, 2026-12-12). */
const WAVE_LINES = 4;
// Each line comes in a little more slowly than her reference's, as Manasa asked (2026-12-15); the light starts once the
// fourth is in.
const LINE_SECONDS = 1.6;
const LINE_APPEAR_SECONDS = 1.4;
const LIGHT_FROM_SECONDS = 6.2;
const LIGHT_PASS_SECONDS = 10.5;
/** Movement: the points along each line. */
export const WAVE_POINTS = 40;

/** Four curved lines across the square that appear one after another and then stay fixed, with a soft light
 * travelling along them from left to right, each line a moment behind the one above. Every other one in a topic
 * curves the other way up. */
function movement(c: number, R: number, seconds: number, built: number, v: Variation): Dot[] {
  'worklet';
  const unit = R / 126;
  const flip = v.flipped ? -1 : 1;
  const travel = Math.max(0, seconds + v.lead - LIGHT_FROM_SECONDS);
  const dots: Dot[] = [];
  for (let line = 0; line < WAVE_LINES; line++) {
    const shown = ease(clamp01((built - line * LINE_SECONDS) / LINE_APPEAR_SECONDS));
    const light = (((travel + LIGHT_PASS_SECONDS - line * 0.32) % LIGHT_PASS_SECONDS) / LIGHT_PASS_SECONDS) * (380 / 252) - 64 / 252;
    for (let i = 0; i < WAVE_POINTS; i++) {
      const along = i / (WAVE_POINTS - 1);
      const glow = travel > 0 ? Math.exp(-((along - light) ** 2) / 0.0165) : 0;
      const curve = (line - (WAVE_LINES - 1) / 2) * 15 + Math.sin(along * Math.PI * 1.82 + 0.2) * 28;
      dots.push({
        x: c - R + 2 * R * along,
        y: c + flip * unit * curve,
        shade: line / (WAVE_LINES - 1),
        scale: shown * Math.sin(Math.PI * along) ** 0.55 * (0.63 + 0.37 * glow),
        tone: 2 - 2 * glow,
      });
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
