// ABOUTME: Tests for exercise time formatting: a listed duration shows as the API rounded it, the running clock
// ABOUTME: shows exact seconds and never a negative time; a length in words names whole minutes or seconds.

import { formatClock, formatDuration, withLength } from './format-duration';

describe('formatDuration', () => {
  it('shows the half-minute length the API sends as m:ss', () => {
    expect(formatDuration(3.5)).toBe('3:30');
    expect(formatDuration(0.5)).toBe('0:30');
    expect(formatDuration(10)).toBe('10:00');
  });
});

describe('formatClock', () => {
  it('shows exact remaining seconds without rounding to 30', () => {
    expect(formatClock(237)).toBe('3:57');
    expect(formatClock(59.6)).toBe('1:00');
  });

  it('never shows negative time', () => {
    expect(formatClock(-4)).toBe('0:00');
  });
});

describe('withLength', () => {
  it('names the length in whole minutes after the label', () => {
    expect(withLength('Meditation', 5.5)).toBe('Meditation · 5\u00a0minutes');
    expect(withLength('Pause the Worry', 1)).toBe('Pause the Worry · 1\u00a0minute');
  });

  it('counts seconds when it is under a minute', () => {
    expect(withLength('Breathing', 0.5)).toBe('Breathing · 30\u00a0seconds');
  });

  it('leaves out whichever part is missing', () => {
    expect(withLength(null, 3)).toBe('3\u00a0minutes');
    expect(withLength('Meditation', null)).toBe('Meditation');
  });
});
