// ABOUTME: Tests the library's layout: topics two to a row with each one's featured exercise, and a topic's own exercises
// ABOUTME: first, then each subcategory's group in the backend's order, even when the backend interleaves two of them.

import type { Exercise } from '@/types/exercise';
import { featuredByTopic, groupBySubcategory, pairs } from './library';

function exercise(id: string, subcategory: string | null, category = 'Stress', recorded = true): Exercise {
  return { id, title: id, description: '', subtitle: null, type: 'Breathing', category, subcategory,
    durationMinutes: 3.5, recorded, audioUrl: null };
}

describe('groupBySubcategory', () => {
  it('keeps the topic’s own exercises first and gathers each subcategory under one heading', () => {
    const listed = [exercise('own', null), exercise('a', 'Stress & Pressure'), exercise('b', 'Boundaries at Work'),
      exercise('c', 'Stress & Pressure')];
    expect(groupBySubcategory(listed).map((g) => [g.subcategory, g.exercises.map((e) => e.id)])).toEqual([
      [null, ['own']],
      ['Stress & Pressure', ['a', 'c']],
      ['Boundaries at Work', ['b']],
    ]);
  });

  it('has no groups for an empty topic', () => {
    expect(groupBySubcategory([])).toEqual([]);
  });
});

describe('pairs', () => {
  it('lays topics two to a row in order, the last alone when the count is odd', () => {
    expect(pairs(['Anxiety', 'Boundaries', 'Sleep'])).toEqual([['Anxiety', 'Boundaries'], ['Sleep']]);
  });
});

describe('featuredByTopic', () => {
  it('features each topic’s first exercise that has a recording, skipping those still coming soon', () => {
    const catalog = [exercise('unrecorded', null, 'Anxiety', false), exercise('calm', null, 'Anxiety'),
      exercise('later', null, 'Anxiety'), exercise('worry', null, 'Managing Worry')];
    const featured = featuredByTopic(catalog);
    expect(featured.get('Anxiety')?.id).toBe('calm');
    expect(featured.get('Managing Worry')?.id).toBe('worry');
  });

  it('features nothing for a topic with no recordings yet', () => {
    expect(featuredByTopic([exercise('unrecorded', null, 'Sleep', false)]).has('Sleep')).toBe(false);
  });
});
