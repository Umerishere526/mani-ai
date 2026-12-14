// ABOUTME: Holds the breathing timing: the ring fills over exactly ten seconds, and the closing line fades fully in, and
// ABOUTME: has time to be read, before the screen fades out and moves on.

import { BREATH_DURATION_MS, COMPLETE_HOLD_MS, LEAVE_MS, LINE_ARRIVE_MS } from './breathing';

describe('breathing timing', () => {
  it('fills over ten seconds', () => {
    expect(BREATH_DURATION_MS).toBe(10_000);
  });

  it('shows the closing line fully, with a second to read it, before it fades out', () => {
    expect(COMPLETE_HOLD_MS - LEAVE_MS - LINE_ARRIVE_MS).toBeGreaterThanOrEqual(1_000);
  });
});
