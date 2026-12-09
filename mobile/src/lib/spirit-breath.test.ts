// ABOUTME: Holds the spirit's breath: it fills, rests while full, empties and rests while small, its halo moving outward
// ABOUTME: with it at a steady brightness; and the dot formations' even cycle.

import { BREATH_SECONDS, GLOW_PEAK, GLOW_STOPS, SPIRIT_BREATH, SPIRIT_BREATH_SECONDS, breathPhase, glowProfile, spiritFullness } from './spirit-breath';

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

describe('glowProfile', () => {
  const brightestAt = (profile: number[]) => profile.indexOf(Math.max(...profile)) / GLOW_STOPS;
  const empty = glowProfile(0);
  const full = glowProfile(SPIRIT_BREATH.in + SPIRIT_BREATH.full / 2);

  it('keeps the halo equally bright at every moment of the breath', () => {
    for (let s = 0; s < SPIRIT_BREATH_SECONDS; s += 0.5) expect(Math.max(...glowProfile(s))).toBeCloseTo(GLOW_PEAK);
  });

  it('leaves the centre dark and fades to nothing at the edge', () => {
    expect(full[0]).toBeLessThan(0.01);
    expect(empty[GLOW_STOPS]).toBe(0);
  });

  it('pushes the halo outward by over a tenth of its radius as the centre fills', () => {
    expect(brightestAt(full) - brightestAt(empty)).toBeGreaterThan(0.1);
  });
});

describe('breathPhase', () => {
  it('is out at the start and end of a breath and fully in halfway through', () => {
    expect(breathPhase(0)).toBeCloseTo(0);
    expect(breathPhase(BREATH_SECONDS / 2)).toBeCloseTo(1);
    expect(breathPhase(BREATH_SECONDS)).toBeCloseTo(0);
  });
});
