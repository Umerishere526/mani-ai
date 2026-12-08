// ABOUTME: Tests the library's layout: topics two to a row with each one's exercise count, the title search, and a
// ABOUTME: topic's own exercises first, then each subcategory's group in the backend's order.

import type { Exercise } from '@/types/exercise';
import { countByTopic, groupBySubcategory, pairs, searchLibrary } from './library';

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

describe('countByTopic', () => {
  it('counts the exercises each topic owns, recorded or not', () => {
    const catalog = [exercise('a', null, 'Anxiety', false), exercise('b', null, 'Anxiety'), exercise('c', null, 'Sleep')];
    expect(countByTopic(catalog).get('Anxiety')).toBe(2);
    expect(countByTopic(catalog).get('Sleep')).toBe(1);
    expect(countByTopic(catalog).has('Stress')).toBe(false);
  });
});

describe('searchLibrary', () => {
  const topics = [{ id: 'Sleep', title: 'Sleep', blurb: '' }, { id: 'Stress', title: 'Stress', blurb: '' }];
  const catalog = [exercise('Sleep story', null, 'Sleep'), exercise('Bee breathing', null, 'Stress')];

  it('matches topic and exercise titles ignoring case', () => {
    const found = searchLibrary('sLeEp', topics, catalog);
    expect(found.topics.map((t) => t.id)).toEqual(['Sleep']);
    expect(found.exercises.map((e) => e.id)).toEqual(['Sleep story']);
  });

  it('finds nothing for a blank query', () => {
    expect(searchLibrary('  ', topics, catalog)).toEqual({ topics: [], exercises: [] });
  });
});
