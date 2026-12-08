// ABOUTME: Holds each formation to the lookbook: every type is a set of dots inside its square, the breathing circles
// ABOUTME: expand and contract with the breath, Stories and Movement build over time yet show formed by default, dots never pop.

import { BREATH_SECONDS } from './spirit-breath';
import { FORMATION_TYPES, FORMED_SECONDS, dotRadius, formationDots, formationType } from './dot-formations';

const SIZE = 200;

describe('formationDots', () => {
  it.each(FORMATION_TYPES)('%s keeps every dot inside its square at any moment', (type) => {
    for (const seconds of [0, 3.7, 11, 29.5]) {
      const dots = formationDots(type, SIZE, seconds);
      expect(dots.length).toBeGreaterThan(100);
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

  it('breathes the concentric circles out over half a breath and back in over the other half', () => {
    const reach = (seconds: number) => Math.max(...formationDots('breathing', SIZE, seconds).map((dot) => dot.x - SIZE / 2));
    expect(reach(BREATH_SECONDS / 2)).toBeGreaterThan(reach(0));
    expect(reach(BREATH_SECONDS)).toBeCloseTo(reach(0));
  });

  it('draws the Stories spiral along its length as it is built, without the spiral growing', () => {
    const early = formationDots('stories', SIZE, 0, 1);
    const late = formationDots('stories', SIZE, 0, FORMED_SECONDS);
    const shown = (dots: typeof early) => dots.filter((dot) => dot.scale > 0).length;
    expect(shown(early)).toBeLessThan(shown(late));
    expect(shown(late)).toBe(late.length);
    early.forEach((dot, i) => {
      expect(dot.x).toBeCloseTo(late[i].x);
      expect(dot.y).toBeCloseTo(late[i].y);
    });
  });

  it('brings the Movement lines in one after another as it is built until all six show', () => {
    const lines = (built: number) => new Set(formationDots('movement', SIZE, 0, built).filter((dot) => dot.scale > 0).map((dot) => dot.shade)).size;
    expect(lines(0)).toBe(1);
    expect(lines(1.5)).toBeLessThan(lines(4));
    expect(lines(FORMED_SECONDS)).toBe(6);
  });

  it.each(FORMATION_TYPES)('shows %s fully formed when it is not being built', (type) => {
    for (const seconds of [0, 2, 13]) {
      expect(formationDots(type, SIZE, seconds).every((dot) => dot.scale > 0)).toBe(true);
    }
  });

  it('moves every Movement dot well up and down as the wave rolls', () => {
    const heights = Array.from({ length: 40 }, (_, step) => formationDots('movement', SIZE, step * 0.2)[0].y);
    expect(Math.max(...heights) - Math.min(...heights)).toBeGreaterThan(SIZE * 0.3);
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

  it('draws dots the same proportion of the formation at every size', () => {
    expect(dotRadius(400) / 400).toBeCloseTo(dotRadius(200) / 200);
    expect(dotRadius(40)).toBe(1);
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
