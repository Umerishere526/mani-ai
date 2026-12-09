// ABOUTME: Holds the breathing timing: the ring fills over exactly one minute, and the question that
// ABOUTME: follows stays fully shown for at least four seconds after it has faded in before the screen moves on.

import { BREATH_DURATION_MS, COMPLETE_HOLD_MS, QUESTION_ARRIVE_MS } from './breathing';

describe('breathing timing', () => {
  it('fills over one minute', () => {
    expect(BREATH_DURATION_MS).toBe(60_000);
  });

  it('leaves the question fully shown for at least four seconds before moving on', () => {
    expect(COMPLETE_HOLD_MS - QUESTION_ARRIVE_MS).toBeGreaterThanOrEqual(4_000);
  });
});
