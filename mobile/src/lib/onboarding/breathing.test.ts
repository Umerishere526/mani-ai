// ABOUTME: Holds the breathing timing: the ring fills over exactly one minute, the screen moves on three seconds after
// ABOUTME: the ring is full, and the question has fully faded in before then.

import { BREATH_DURATION_MS, COMPLETE_HOLD_MS, QUESTION_ARRIVE_MS } from './breathing';

describe('breathing timing', () => {
  it('fills over one minute', () => {
    expect(BREATH_DURATION_MS).toBe(60_000);
  });

  it('moves on three seconds after the ring is full', () => {
    expect(COMPLETE_HOLD_MS).toBe(3_000);
  });

  it('shows the question fully before moving on', () => {
    expect(QUESTION_ARRIVE_MS).toBeLessThan(COMPLETE_HOLD_MS);
  });
});
