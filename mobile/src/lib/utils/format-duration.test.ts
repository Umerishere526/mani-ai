// ABOUTME: Tests for exercise time formatting: the running clock
// ABOUTME: shows exact seconds and never a negative time; a length names the nearest whole minute or seconds.

import { formatClock, formatShortLength, withLength } from './format-duration';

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
  it('names the length in the nearest whole minute after the label', () => {
    expect(withLength('Meditation', 5.5)).toBe('Meditation · 6\u00a0minutes');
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

describe('formatShortLength', () => {
  it('gives the nearest whole minute as the Library capsules show it', () => {
    expect(formatShortLength(4)).toBe('4\u00a0min');
    expect(formatShortLength(4.5)).toBe('5\u00a0min');
  });

  it('gives seconds under a minute', () => {
    expect(formatShortLength(0.5)).toBe('30\u00a0sec');
  });
});
