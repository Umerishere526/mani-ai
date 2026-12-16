// ABOUTME: Tests the library's layout: topics two to a row with each one's exercise count, the search over titles and
// ABOUTME: topics, a topic's own exercises first, then each subcategory's group, by type, and each exercise's place in its type.

import type { Exercise, Topic } from '@/types/exercise';
import { groupBySubcategory, inHomeOrder, inTypeOrder, ownTopicVariants, pairs, recordedOnly, searchLibrary, typeVariants } from './library';

function exercise(id: string, subcategory: string | null, category = 'Stress', recorded = true): Exercise {
  return { id, title: id, description: '', subtitle: null, type: 'Breathing', category, subcategory,
    durationMinutes: 3.5, recorded, audioUrl: null };
}

describe('inTypeOrder', () => {
  it('lists breathing, then meditation, visualization, story, insight and movement, keeping the order within a type', () => {
    const typed = (id: string, type: string | null): Exercise => ({ ...exercise(id, null), type });
    const listed = [typed('walk', 'Movement'), typed('tale', 'Story'), typed('sit', 'Meditation'), typed('odd', null),
      typed('breath-1', 'Breathing'), typed('see', 'Visualization'), typed('know', 'Insight'), typed('breath-2', 'Breathing')];
    expect(inTypeOrder(listed).map((e) => e.id)).toEqual(['breath-1', 'breath-2', 'sit', 'see', 'tale', 'know', 'walk', 'odd']);
  });
});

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

describe('typeVariants', () => {
  it('numbers each exercise among those of its own type before it, from 0', () => {
    const listed = [exercise('a', null), { ...exercise('b', null), type: 'Meditation' }, exercise('c', null),
      { ...exercise('d', null), type: 'Meditation' }, exercise('e', 'Stress & Pressure')];
    expect(Object.fromEntries(typeVariants(listed))).toEqual({ a: 0, b: 0, c: 1, d: 1, e: 2 });
  });
});

describe('ownTopicVariants', () => {
  it('numbers each exercise by type within its own topic, as that topic screen does', () => {
    const typed = (id: string, type: string, category: string): Exercise => ({ ...exercise(id, null, category), type });
    const catalog = [typed('a', 'Meditation', 'Sleep'), typed('b', 'Breathing', 'Sleep'), typed('c', 'Breathing', 'Sleep'),
      typed('d', 'Breathing', 'Stress')];
    expect(Object.fromEntries(ownTopicVariants(catalog))).toEqual({ a: 0, b: 0, c: 1, d: 0 });
  });
});

describe('pairs', () => {
  it('lays topics two to a row in order, the last alone when the count is odd', () => {
    expect(pairs(['Anxiety', 'Boundaries', 'Sleep'])).toEqual([['Anxiety', 'Boundaries'], ['Sleep']]);
  });
});

describe('inHomeOrder', () => {
  it('puts the green topics down the left column and the blue down the right, with an unplaced topic last', () => {
    const topic = (id: string): Topic => ({ id, title: id, blurb: '', recordedCount: 1 });
    const fromBackend = ['Sleep', 'Grief', 'Stress', 'Anxiety', 'Boundaries', 'ManagingWorry', 'Burnout', 'BuildingHabits', 'LoveRelationships', 'EmotionalIntelligence', 'WorkplaceChallenges'];
    const rows = pairs(inHomeOrder(fromBackend.map(topic)).map((t) => t.id));
    expect(rows).toEqual([
      ['Boundaries', 'Anxiety'],
      ['BuildingHabits', 'Burnout'],
      ['LoveRelationships', 'EmotionalIntelligence'],
      ['Stress', 'ManagingWorry'],
      ['WorkplaceChallenges', 'Sleep'],
      ['Grief'],
    ]);
  });
});

describe('recordedOnly', () => {
  it('leaves out every exercise that has no recording yet', () => {
    const catalog = [exercise('a', null, 'Anxiety', false), exercise('b', null, 'Anxiety'), exercise('c', null, 'Sleep', false)];
    expect(recordedOnly(catalog).map((e) => e.id)).toEqual(['b']);
  });
});

describe('searchLibrary', () => {
  const topics = [{ id: 'Sleep', title: 'Sleep', blurb: '', recordedCount: 2 }, { id: 'Stress', title: 'Stress', blurb: '', recordedCount: 0 }];
  const catalog = [exercise('Sleep story', null, 'Sleep'), exercise('Bee breathing', null, 'Stress')];

  it('matches topic and exercise titles ignoring case', () => {
    const found = searchLibrary('sLeEp', topics, catalog);
    expect(found.topics.map((t) => t.id)).toEqual(['Sleep']);
    expect(found.exercises.map((e) => e.id)).toEqual(['Sleep story']);
  });

  it('lists a matching topic’s other exercises after those matching by title, each once', () => {
    const sleepCatalog = [exercise('Resting Pose', null, 'Sleep'), ...catalog, exercise('Sleepy stretch', null, 'Stress')];
    expect(searchLibrary('sleep', topics, sleepCatalog).exercises.map((e) => e.id)).toEqual(['Sleep story', 'Sleepy stretch', 'Resting Pose']);
  });

  it('finds nothing for a blank query', () => {
    expect(searchLibrary('  ', topics, catalog)).toEqual({ topics: [], exercises: [] });
  });
});
