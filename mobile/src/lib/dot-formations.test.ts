// ABOUTME: Holds each formation to the lookbook: every type is a set of dots inside its square, the breathing circles
// ABOUTME: expand and contract with the breath, recycling dots never pop, and an exercise's type picks its formation.

import { BREATH_SECONDS } from './spirit-breath';
import { FORMATION_TYPES, dotRadius, formationDots, formationType } from './dot-formations';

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
