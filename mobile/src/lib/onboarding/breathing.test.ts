// ABOUTME: Holds the breathing timing: the ring fills over exactly forty seconds, the screen moves on three seconds after
// ABOUTME: the ring is full, and the question fades fully in, and has time to be read, before the screen fades out.

import { BREATH_DURATION_MS, COMPLETE_HOLD_MS, LEAVE_MS, QUESTION_ARRIVE_MS } from './breathing';

describe('breathing timing', () => {
  it('fills over forty seconds', () => {
    expect(BREATH_DURATION_MS).toBe(40_000);
  });

  it('moves on three seconds after the ring is full', () => {
    expect(COMPLETE_HOLD_MS).toBe(3_000);
  });

  it('shows the question fully, and leaves time to read it, before it fades out', () => {
    expect(QUESTION_ARRIVE_MS + LEAVE_MS).toBeLessThan(COMPLETE_HOLD_MS);
  });
});
