// ABOUTME: Holds the client's breathing timing: the ring fills over exactly one minute, never past full, and the
// ABOUTME: screen moves on three seconds after that.

import { ADVANCE_AT_MS, BREATH_DURATION_MS, COMPLETE_HOLD_MS, percentAt, progressAt } from './breathing';

describe('breathing timing', () => {
  it('fills over one minute and holds for three seconds', () => {
    expect(BREATH_DURATION_MS).toBe(60_000);
    expect(COMPLETE_HOLD_MS).toBe(3_000);
    expect(ADVANCE_AT_MS).toBe(63_000);
  });

  it('reports the fill as a clamped fraction and a whole percentage', () => {
    expect(progressAt(-500)).toBe(0);
    expect(progressAt(30_000)).toBe(0.5);
    expect(progressAt(90_000)).toBe(1);
    expect(percentAt(0)).toBe(0);
    expect(percentAt(45_300)).toBe(76);
    expect(percentAt(60_000)).toBe(100);
  });
});
