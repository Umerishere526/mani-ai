// ABOUTME: Daily Practice stays the same all day, moves to the next featured exercise the next day and comes round
// ABOUTME: again, and is null when nothing is featured.

import { dailyPractice } from './daily-practice';

const featured = ['Calm Your Mind', 'Deep Release', 'Monkey Anchor'];

describe('dailyPractice', () => {
  it('keeps one practice from morning to night', () => {
    expect(dailyPractice(featured, new Date(2026, 11, 16, 0, 5))).toBe(dailyPractice(featured, new Date(2026, 11, 16, 23, 55)));
  });

  it('moves to the next featured exercise each day and comes round again', () => {
    const days = [16, 17, 18, 19].map((date) => dailyPractice(featured, new Date(2026, 11, date, 9)));
    expect(new Set(days.slice(0, 3)).size).toBe(3);
    expect(days[3]).toBe(days[0]);
  });

  it('features nothing when no exercise is featured', () => {
    expect(dailyPractice([], new Date(2026, 11, 16))).toBeNull();
  });
});
