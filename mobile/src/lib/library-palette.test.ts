// ABOUTME: Holds the Library palette to the lookbook: every topic colours all six exercise types and settles each into
// ABOUTME: shades of its dot colour, Home capsules lighten down each column, Stress apart from its Home colour, unknown topics too.

import { FORMATION_TYPES } from './dot-formations';
import { TOPIC_PALETTES, topicPalette } from './library-palette';

describe('topicPalette', () => {
  it.each(Object.keys(TOPIC_PALETTES))('%s gives every exercise type a capsule, a dot colour and its completion shades', (topic) => {
    const palette = topicPalette(topic);
    for (const type of FORMATION_TYPES) {
      expect(palette.capsules[type]).toMatch(/^#[0-9A-F]{6}$/);
      expect(palette.dots[type]).toMatch(/^#[0-9A-F]{6}$/);
      expect(palette.completion[type]).toHaveLength(4);
      expect(palette.completion[type]).toContain(palette.dots[type]);
    }
  });

  it('gives Stress a second completion row for Insight, Stories and Movement', () => {
    const stress = topicPalette('Stress');
    expect(stress.completion.breathing).toEqual(['#C2D0B2', '#A0B38A', '#849B70', '#687F55']);
    expect(stress.completion.movement).toEqual(['#D5DFC8', '#BACBA7', '#A0B38A', '#849B70']);
  });

  it('lightens the Library Home capsules row by row down the green column and the blue one', () => {
    const brightness = (hex: string) => [1, 3, 5].reduce((sum, at) => sum + parseInt(hex.slice(at, at + 2), 16), 0);
    const green = ['Boundaries', 'BuildingHabits', 'LoveRelationships', 'Stress', 'WorkplaceChallenges'];
    const blue = ['Anxiety', 'Burnout', 'EmotionalIntelligence', 'ManagingWorry', 'Sleep'];
    for (const column of [green, blue]) {
      const shades = column.map((topic) => brightness(topicPalette(topic).home));
      expect(shades).toEqual([...shades].sort((a, b) => a - b));
    }
  });

  it('sets the Stress screen on a background apart from its Library Home colour', () => {
    const stress = topicPalette('Stress');
    expect(stress.background).not.toBe(stress.home);
  });

  it('falls back to the first topic for one it does not know', () => {
    expect(topicPalette('NotATopic')).toBe(TOPIC_PALETTES.Boundaries);
  });
});
