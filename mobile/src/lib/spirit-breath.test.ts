// ABOUTME: Holds the spirit's breath: it fills, rests while full, empties and rests while small, and the centre grows
// ABOUTME: from two thirds of its size to full with it; and the dot formations' even cycle.

import { BREATH_SECONDS, SPIRIT_BREATH, SPIRIT_BREATH_SECONDS, breathPhase, spiritFullness, spiritRadius } from './spirit-breath';

describe('spiritFullness', () => {
  it('fills over the in-breath, holds full, empties over the out-breath and holds small', () => {
    expect(spiritFullness(0)).toBeCloseTo(0);
    expect(spiritFullness(SPIRIT_BREATH.in / 2)).toBeCloseTo(0.5);
    expect(spiritFullness(SPIRIT_BREATH.in + SPIRIT_BREATH.full / 2)).toBe(1);
    expect(spiritFullness(SPIRIT_BREATH.in + SPIRIT_BREATH.full + SPIRIT_BREATH.out)).toBeCloseTo(0);
    expect(spiritFullness(SPIRIT_BREATH_SECONDS - SPIRIT_BREATH.empty / 2)).toBe(0);
  });

  it('repeats every breath, including before the clock starts', () => {
    expect(spiritFullness(1 + SPIRIT_BREATH_SECONDS)).toBeCloseTo(spiritFullness(1));
    expect(spiritFullness(-SPIRIT_BREATH_SECONDS + 1)).toBeCloseTo(spiritFullness(1));
  });
});

describe('spiritRadius', () => {
  it('grows from two thirds of its full size when empty to full', () => {
    const full = spiritRadius(100, 1);
    expect(spiritRadius(100, 0)).toBeCloseTo(full * 0.66);
  });
});

describe('breathPhase', () => {
  it('is out at the start and end of a breath and fully in halfway through', () => {
    expect(breathPhase(0)).toBeCloseTo(0);
    expect(breathPhase(BREATH_SECONDS / 2)).toBeCloseTo(1);
    expect(breathPhase(BREATH_SECONDS)).toBeCloseTo(0);
  });
});
