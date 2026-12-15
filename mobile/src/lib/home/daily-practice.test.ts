// ABOUTME: Daily Practice starts at the rotation's first exercise on a person's first day, stays all day, moves on at
// ABOUTME: local midnight and starts over after the last; it is null when the rotation is empty.

import { dailyPractice, localDay, parseFirstDay } from './daily-practice';

const rotation = ['Breathe In Calm', 'Finding Calm', 'Release the Tension'];
const firstDay = localDay(new Date(2026, 11, 16, 14));

describe('dailyPractice', () => {
  it('opens with the first exercise on their first day and keeps it until midnight', () => {
    expect(dailyPractice(rotation, new Date(2026, 11, 16, 0, 5), firstDay)).toBe('Breathe In Calm');
    expect(dailyPractice(rotation, new Date(2026, 11, 16, 23, 55), firstDay)).toBe('Breathe In Calm');
  });

  it('moves to the next exercise each day and starts over after the last', () => {
    const days = [17, 18, 19].map((date) => dailyPractice(rotation, new Date(2026, 11, date, 9), firstDay));
    expect(days).toEqual(['Finding Calm', 'Release the Tension', 'Breathe In Calm']);
  });

  it('stays in the rotation when the clock is set back before their first day', () => {
    expect(dailyPractice(rotation, new Date(2026, 11, 15, 9), firstDay)).toBe('Release the Tension');
  });

  it('shows nothing when the rotation is empty', () => {
    expect(dailyPractice([], new Date(2026, 11, 16), firstDay)).toBeNull();
  });
});

describe('parseFirstDay', () => {
  it('reads a kept day and treats anything else as none kept', () => {
    expect(parseFirstDay(String(firstDay))).toBe(firstDay);
    expect(parseFirstDay(null)).toBeNull();
    expect(parseFirstDay('not a day')).toBeNull();
  });
});
