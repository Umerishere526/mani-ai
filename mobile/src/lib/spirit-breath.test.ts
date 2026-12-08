// ABOUTME: Holds the spirit's breath: smallest at the start and end of an eight-second cycle, fullest halfway, the
// ABOUTME: centre growing from 78% to its full size with it and lifting a little with the voice.

import { BREATH_SECONDS, breathPhase, spiritRadius } from './spirit-breath';

describe('breathPhase', () => {
  it('is out at the start and end of a breath and fully in halfway through', () => {
    expect(breathPhase(0)).toBeCloseTo(0);
    expect(breathPhase(BREATH_SECONDS / 2)).toBeCloseTo(1);
    expect(breathPhase(BREATH_SECONDS)).toBeCloseTo(0);
  });
});

describe('spiritRadius', () => {
  it('grows from 78% of its full size on the out-breath to full on the in-breath, lifted by the voice', () => {
    const full = spiritRadius(100, 1, 0);
    expect(spiritRadius(100, 0, 0)).toBeCloseTo(full * 0.78);
    expect(spiritRadius(100, 1, 0.5)).toBeCloseTo(full * 1.03);
  });
});
