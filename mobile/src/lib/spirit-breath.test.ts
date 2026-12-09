// ABOUTME: Holds the breath: it fills, rests while full, empties and rests while small; the spirit's and the ring's are
// ABOUTME: slow; the spirit's halo moves outward at a steady brightness; and the dot formations' even cycle.

import { BREATH_SECONDS, GLOW_PEAK, GLOW_STOPS, RING_BREATH, SPIRIT_BREATH, breathFullness, breathPhase, breathSeconds, glowProfile } from './spirit-breath';

describe('breathFullness', () => {
  it('fills over the in-breath, holds full, empties over the out-breath and holds small', () => {
    expect(breathFullness(0, SPIRIT_BREATH)).toBeCloseTo(0);
    expect(breathFullness(SPIRIT_BREATH.in / 2, SPIRIT_BREATH)).toBeCloseTo(0.5);
    expect(breathFullness(SPIRIT_BREATH.in + SPIRIT_BREATH.full / 2, SPIRIT_BREATH)).toBe(1);
    expect(breathFullness(SPIRIT_BREATH.in + SPIRIT_BREATH.full + SPIRIT_BREATH.out, SPIRIT_BREATH)).toBeCloseTo(0);
    expect(breathFullness(breathSeconds(SPIRIT_BREATH) - SPIRIT_BREATH.empty / 2, SPIRIT_BREATH)).toBe(0);
  });

  it('repeats every breath, including before the clock starts', () => {
    const cycle = breathSeconds(SPIRIT_BREATH);
    expect(breathFullness(1 + cycle, SPIRIT_BREATH)).toBeCloseTo(breathFullness(1, SPIRIT_BREATH));
    expect(breathFullness(-cycle + 1, SPIRIT_BREATH)).toBeCloseTo(breathFullness(1, SPIRIT_BREATH));
  });
});

describe('the spirit and the ring breathe slowly', () => {
  it('takes the spirit at least twelve seconds per breath, five breaths a minute at most', () => {
    expect(breathSeconds(SPIRIT_BREATH)).toBeGreaterThanOrEqual(12);
  });

  it('gives the ring six whole breaths in its minute, so it is at rest when the ring is full', () => {
    expect(60 / breathSeconds(RING_BREATH)).toBe(6);
    expect(breathFullness(60, RING_BREATH)).toBeCloseTo(0);
  });
});

describe('glowProfile', () => {
  const brightestAt = (profile: number[]) => profile.indexOf(Math.max(...profile)) / GLOW_STOPS;
  const empty = glowProfile(0);
  const full = glowProfile(SPIRIT_BREATH.in + SPIRIT_BREATH.full / 2);

  it('keeps the halo equally bright at every moment of the breath', () => {
    for (let s = 0; s < breathSeconds(SPIRIT_BREATH); s += 0.5) expect(Math.max(...glowProfile(s))).toBeCloseTo(GLOW_PEAK);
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
