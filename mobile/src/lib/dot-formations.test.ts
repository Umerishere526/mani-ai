// ABOUTME: Holds each formation to Manasa's motion reference: dots inside their square, the rings breathing in their own
// ABOUTME: shades, Stories and Movement building and then holding still while their shades move, and no two in a topic alike.

import { FORMATION_TYPES, FORMED_SECONDS, WAVE_POINTS, dotRadius, formationDots, formationType, type Dot } from './dot-formations';

const SIZE = 200;

describe('formationDots', () => {
  it.each(FORMATION_TYPES)('%s keeps every dot inside its square at any moment, whatever its place in a topic', (type) => {
    for (const [seconds, variant] of [[0, 0], [3.7, 1], [11, 2], [29.5, 5]]) {
      const dots = formationDots(type, SIZE, seconds, FORMED_SECONDS, variant);
      expect(dots.length).toBeGreaterThan(0);
      for (const dot of dots) {
        expect(dot.x).toBeGreaterThanOrEqual(dotRadius(SIZE));
        expect(dot.x).toBeLessThanOrEqual(SIZE - dotRadius(SIZE));
        expect(dot.y).toBeGreaterThanOrEqual(dotRadius(SIZE));
        expect(dot.y).toBeLessThanOrEqual(SIZE - dotRadius(SIZE));
        expect(dot.shade).toBeGreaterThanOrEqual(0);
        expect(dot.shade).toBeLessThanOrEqual(1);
        expect(dot.scale).toBeGreaterThanOrEqual(0);
        expect(dot.scale).toBeLessThanOrEqual(1);
      }
    }
  });

  it('keeps the same number of dots in a formation as it moves', () => {
    for (const type of FORMATION_TYPES) {
      expect(formationDots(type, SIZE, 7.3)).toHaveLength(formationDots(type, SIZE, 0).length);
    }
  });

  it('breathes the rings out and back over eighteen seconds, each ring keeping its one shade', () => {
    const reach = (seconds: number) => Math.max(...formationDots('breathing', SIZE, seconds).map((dot) => dot.x - SIZE / 2));
    expect(reach(9)).toBeGreaterThan(reach(0));
    expect(reach(18)).toBeCloseTo(reach(0));
    const tones = (seconds: number) => formationDots('breathing', SIZE, seconds).map((dot) => dot.tone);
    expect(tones(5)).toEqual(tones(0));
    expect(new Set(tones(0)).size).toBe(4);
  });

  it('holds the Meditation grid in place and size while a lighter shade passes slowly through it', () => {
    const early = formationDots('meditation', SIZE, 0);
    const later = formationDots('meditation', SIZE, 9);
    early.forEach((dot, i) => {
      expect([later[i].x, later[i].y, later[i].scale]).toEqual([dot.x, dot.y, dot.scale]);
    });
    const lightestAt = (dots: Dot[]) => dots.reduce((best, dot) => ((dot.tone ?? 9) < (best.tone ?? 9) ? dot : best)).x;
    expect(lightestAt(later)).toBeGreaterThan(lightestAt(early));
  });

  it('passes a shade through the Meditation grid that stands out from the rest of it, as her reference does', () => {
    const tones = formationDots('meditation', SIZE, 8).map((dot) => dot.tone ?? 0);
    expect(Math.max(...tones) - Math.min(...tones)).toBeGreaterThanOrEqual(2.5);
  });

  it('turns the Visualization sphere left to right about its vertical axis, every dot near its height', () => {
    const at = (seconds: number) => formationDots('visualization', SIZE, seconds);
    const still = at(0);
    const later = at(2);
    // Each dot only drifts a little about its place (Manasa, 2026-12-16).
    later.forEach((dot, i) => expect(Math.abs(dot.y - still[i].y)).toBeLessThan(SIZE * 0.02));
    // The near side's dots (the larger ones) move right; the far side's move left.
    const near = still.map((dot, i) => ({ moved: later[i].x - dot.x, scale: dot.scale })).filter(({ scale }) => scale > 0.75);
    expect(near.length).toBeGreaterThan(0);
    expect(near.filter(({ moved }) => moved > 0).length).toBeGreaterThan(near.length * 0.8);
  });

  it('centres the finished Stories spiral in its card (Manasa, 2026-12-15)', () => {
    for (const variant of [0, 1, 2]) {
      const formed = formationDots('stories', SIZE, 0, FORMED_SECONDS, variant);
      const xs = formed.map((dot) => dot.x);
      const ys = formed.map((dot) => dot.y);
      expect((Math.min(...xs) + Math.max(...xs)) / 2).toBeCloseTo(SIZE / 2, 0);
      expect((Math.min(...ys) + Math.max(...ys)) / 2).toBeCloseTo(SIZE / 2, 0);
    }
  });

  it('gives the Visualization sphere lighter and darker dots with a lighter shade passing across them', () => {
    const tones = formationDots('visualization', SIZE, 0).map((dot) => dot.tone ?? 0);
    expect(Math.max(...tones) - Math.min(...tones)).toBeGreaterThanOrEqual(1.5);
    // Dots the pass lifts leave their own two shades; where they sit moves left to right.
    const passAt = (seconds: number) => {
      const lifted = formationDots('visualization', SIZE, seconds).filter((dot) => Math.min(Math.abs((dot.tone ?? 0) - 0.6), Math.abs((dot.tone ?? 0) - 2.4)) > 0.3);
      return lifted.reduce((sum, dot) => sum + dot.x, 0) / lifted.length;
    };
    expect(passAt(10)).toBeGreaterThan(passAt(5));
  });

  it('draws the Stories spiral from one centre dot, one dot at a time, each in its final place', () => {
    const shown = (built: number) => formationDots('stories', SIZE, 0, built).filter((dot) => dot.scale > 0);
    expect(shown(0.1)).toHaveLength(1);
    expect(shown(5).length).toBeLessThanOrEqual(10);
    const early = formationDots('stories', SIZE, 0, 5);
    const formed = formationDots('stories', SIZE, 0, FORMED_SECONDS);
    expect(formed.every((dot) => dot.scale > 0)).toBe(true);
    early.forEach((dot, i) => {
      expect(dot.x).toBeCloseTo(formed[i].x);
      expect(dot.y).toBeCloseTo(formed[i].y);
    });
  });

  it('holds the finished Stories spiral still and recolours it dot by dot from the centre', () => {
    const formed = (seconds: number) => formationDots('stories', SIZE, seconds, FORMED_SECONDS);
    const start = formed(FORMED_SECONDS);
    const recolouring = formed(FORMED_SECONDS + 10);
    recolouring.forEach((dot, i) => expect([dot.x, dot.y]).toEqual([start[i].x, start[i].y]));
    const changed = recolouring.map((dot, i) => dot.tone !== start[i].tone);
    expect(changed[0]).toBe(true);
    expect(changed[changed.length - 1]).toBe(false);
    expect(changed.indexOf(false)).toBe(changed.lastIndexOf(true) + 1);
  });

  it('fills each Stories dot from the darkest shade to the lightest and back, one shade a pass, never jumping', () => {
    const toneAt = (seconds: number) => formationDots('stories', SIZE, seconds, FORMED_SECONDS)[0].tone ?? 0;
    // Drawn in the darkest shade; the fill begins 2 seconds after the spiral is drawn, with no jump.
    expect(toneAt(FORMED_SECONDS)).toBe(3);
    expect(toneAt(FORMED_SECONDS + 2.01)).toBeCloseTo(3, 1);
    // Each pass moves through the spiral at the pace it formed, so the next reaches the first dot a spiral later.
    expect(toneAt(FORMED_SECONDS + 4)).toBeCloseTo(2);
    expect(toneAt(2 * FORMED_SECONDS + 4)).toBeCloseTo(1);
    expect(toneAt(3 * FORMED_SECONDS + 4)).toBeCloseTo(0);
    // Then back through the earlier shades to the darkest, one a pass, and on to the lightest again (Manasa, 2026-12-17).
    expect(toneAt(4 * FORMED_SECONDS + 4)).toBeCloseTo(1);
    expect(toneAt(5 * FORMED_SECONDS + 4)).toBeCloseTo(2);
    expect(toneAt(6 * FORMED_SECONDS + 4)).toBeCloseTo(3);
    expect(toneAt(7 * FORMED_SECONDS + 4)).toBeCloseTo(2);
    // No dot changes shade by more than a step's worth between frames a tenth of a second apart.
    const tones = (seconds: number) => formationDots('stories', SIZE, seconds, FORMED_SECONDS).map((dot) => dot.tone ?? 0);
    for (let seconds = FORMED_SECONDS; seconds < 8 * FORMED_SECONDS; seconds += 0.1) {
      const [before, after] = [tones(seconds), tones(seconds + 0.1)];
      expect(Math.max(...after.map((tone, i) => Math.abs(tone - before[i])))).toBeLessThan(0.5);
    }
  });

  it('brings exactly four Movement lines in one at a time, then holds them while a light travels left to right', () => {
    const lines = (built: number) => {
      const dots = formationDots('movement', SIZE, 0, built);
      return Array.from({ length: dots.length / WAVE_POINTS }, (_, line) => dots[line * WAVE_POINTS + WAVE_POINTS / 2])
        .filter((dot) => dot.scale > 0).length;
    };
    expect(formationDots('movement', SIZE, 0)).toHaveLength(4 * WAVE_POINTS);
    expect(lines(0.5)).toBe(1);
    expect(lines(2)).toBe(2);
    expect(lines(FORMED_SECONDS)).toBe(4);
    const at = (seconds: number) => formationDots('movement', SIZE, seconds).slice(0, WAVE_POINTS);
    at(8).forEach((dot, i) => expect(dot.y).toBeCloseTo(at(14)[i].y));
    const brightestX = (seconds: number) => at(seconds).reduce((best, dot) => ((dot.tone ?? 9) < (best.tone ?? 9) ? dot : best)).x;
    expect(brightestX(10)).toBeGreaterThan(brightestX(8));
  });

  it.each(FORMATION_TYPES)('never draws two %s formations in a topic alike', (type) => {
    for (let variant = 0; variant < 3; variant++) {
      const look = (at: number) => formationDots(type, SIZE, 20, FORMED_SECONDS, at).map((dot) => [dot.x, dot.y, dot.tone]);
      expect(look(variant + 1)).not.toEqual(look(variant));
    }
  });

  it.each(['breathing', 'meditation', 'visualization', 'insight', 'stories'] as const)('shows %s fully formed when it is not being built', (type) => {
    for (const seconds of [0, 2, 13]) {
      expect(formationDots(type, SIZE, seconds).every((dot) => dot.scale > 0)).toBe(true);
    }
  });

  it.each(FORMATION_TYPES)('%s never lets a visible dot jump between one frame and the next', (type) => {
    const frame = 1 / 60;
    for (let seconds = 0; seconds < 40; seconds += 0.37) {
      const before = formationDots(type, SIZE, seconds);
      const after = formationDots(type, SIZE, seconds + frame);
      before.forEach((dot, i) => {
        const moved = Math.hypot(after[i].x - dot.x, after[i].y - dot.y);
        expect(moved * Math.max(dot.scale, after[i].scale)).toBeLessThan(SIZE * 0.01);
      });
    }
  });

  it('draws dots the same proportion of the formation at every size, never too small to see', () => {
    expect(dotRadius(400) / 400).toBeCloseTo(dotRadius(200) / 200);
    expect(dotRadius(40)).toBeGreaterThanOrEqual(1.1);
  });
});

describe('formationType', () => {
  it('matches the catalog’s type names whatever their case and falls back to breathing', () => {
    expect(formationType('Movement')).toBe('movement');
    expect(formationType('Story')).toBe('stories');
    expect(formationType(' visualization ')).toBe('visualization');
    expect(formationType('Daily Insight')).toBe('breathing');
    expect(formationType(null)).toBe('breathing');
  });
});
