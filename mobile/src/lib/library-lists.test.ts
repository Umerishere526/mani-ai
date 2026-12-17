// ABOUTME: Tests the device-side lists: the latest opened exercise leads and is never listed twice, the list stays
// ABOUTME: within its limit, a favourite toggles on and off, ids resolve in list order, and Favorites group by type.

import type { Exercise } from '@/types/exercise';
import { inOrder, parseIds, shownList, toggled, withRecent } from './library-lists';

describe('withRecent', () => {
  it('puts the opened exercise first and drops its earlier place', () => {
    expect(withRecent(['a', 'b', 'c'], 'b')).toEqual(['b', 'a', 'c']);
  });

  it('keeps only the newest ids once the limit is reached', () => {
    expect(withRecent(['a', 'b', 'c'], 'd', 3)).toEqual(['d', 'a', 'b']);
  });
});

describe('toggled', () => {
  it('adds an id that is not a favourite and removes one that is', () => {
    expect(toggled(['a'], 'b')).toEqual(['a', 'b']);
    expect(toggled(['a', 'b'], 'a')).toEqual(['b']);
  });
});

describe('inOrder', () => {
  it('resolves ids in list order and skips ones no longer in the catalog', () => {
    const items = [{ id: 'x' }, { id: 'y' }];
    expect(inOrder(['y', 'gone', 'x'], items)).toEqual([{ id: 'y' }, { id: 'x' }]);
  });
});

describe('shownList', () => {
  const typed = (id: string, type: string): Exercise => ({ id, title: id, description: '', subtitle: null, type,
    category: 'Stress', subcategory: null, durationMinutes: 3, recorded: true, audioUrl: null });
  const catalog = [typed('walk', 'Movement'), typed('tale', 'Story'), typed('breath-1', 'Breathing'),
    typed('see', 'Visualization'), typed('breath-2', 'Breathing'), typed('know', 'Insight'), typed('sit', 'Meditation')];
  const marked = ['walk', 'breath-2', 'know', 'tale', 'sit', 'breath-1', 'see'];

  it('groups Favorites by type from Breathing to Movement, each type in the order it was marked', () => {
    expect(shownList('favorites', marked, catalog).map((e) => e.id))
      .toEqual(['breath-2', 'breath-1', 'sit', 'see', 'tale', 'know', 'walk']);
  });

  it('keeps Recently Used latest first, whatever the types', () => {
    expect(shownList('recent', marked, catalog).map((e) => e.id)).toEqual(marked);
  });
});

describe('parseIds', () => {
  it('reads a stored list and treats anything else as empty', () => {
    expect(parseIds('["a","b"]')).toEqual(['a', 'b']);
    expect(parseIds(null)).toEqual([]);
    expect(parseIds('not json')).toEqual([]);
    expect(parseIds('{"a":1}')).toEqual([]);
  });
});
