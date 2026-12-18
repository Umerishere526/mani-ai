// ABOUTME: Tests for exercise time formatting: the running clock
// ABOUTME: shows exact seconds and never a negative time; a length names the nearest whole minute or seconds.

import { formatClock, formatShortLength } from './format-duration';

describe('formatClock', () => {
  it('shows exact remaining seconds without rounding to 30', () => {
    expect(formatClock(237)).toBe('3:57');
    expect(formatClock(59.6)).toBe('1:00');
  });

  it('never shows negative time', () => {
    expect(formatClock(-4)).toBe('0:00');
  });
});

describe('formatShortLength', () => {
  it('gives the nearest whole minute as the Library capsules show it', () => {
    expect(formatShortLength(4)).toBe('4\u00a0min');
    expect(formatShortLength(4.5)).toBe('5\u00a0min');
  });

  it('gives seconds under a minute', () => {
    expect(formatShortLength(0.5)).toBe('30\u00a0sec');
  });
});
