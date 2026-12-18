// ABOUTME: Holds the Library palette: a topic's screen is the colour of its Library Home capsule, its six exercise
// ABOUTME: types are shades of that colour, and its dots and four shades are light enough to be seen on every one of them.

import { FORMATION_TYPES } from './dot-formations';
import { TOPIC_PALETTES, topicPalette } from './library-palette';

const channels = (hex: string) => [1, 3, 5].map((at) => parseInt(hex.slice(at, at + 2), 16));
const brightness = (hex: string) => channels(hex).reduce((sum, value) => sum + value, 0);

/** WCAG relative luminance, for the contrast between a dot and the capsule it sits on. */
function luminance(hex: string): number {
  const [r, g, b] = channels(hex).map((value) => {
    const share = value / 255;
    return share <= 0.03928 ? share / 12.92 : ((share + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function contrast(a: string, b: string): number {
  const [light, dark] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (light + 0.05) / (dark + 0.05);
}

describe('topicPalette', () => {
  const topics = Object.keys(TOPIC_PALETTES);

  it.each(topics)('%s opens on the colour of its Library Home capsule', (topic) => {
    const palette = topicPalette(topic);
    expect(palette.background).toBe(palette.home);
    expect(palette.playButton).toBe(palette.home);
  });

  it.each(topics)('%s gives each exercise type its own shade, darkest for Breathing and lightest for Movement', (topic) => {
    const shades = FORMATION_TYPES.map((type) => brightness(topicPalette(topic).capsules[type]));
    expect(new Set(shades).size).toBe(FORMATION_TYPES.length);
    expect(shades).toEqual([...shades].sort((a, b) => a - b));
  });

  it.each(topics)('%s draws dots that stand out on every capsule', (topic) => {
    const palette = topicPalette(topic);
    for (const type of FORMATION_TYPES) {
      expect(palette.capsules[type]).toMatch(/^#[0-9A-F]{6}$/);
      expect(contrast(palette.dots[type], palette.capsules[type])).toBeGreaterThanOrEqual(3);
    }
  });

  it.each(topics)('%s gives each type four shades, lightest first, each clear on its capsule', (topic) => {
    const palette = topicPalette(topic);
    for (const type of FORMATION_TYPES) {
      const shades = palette.gradients[type].map(brightness);
      expect(shades).toEqual([...shades].sort((a, b) => b - a));
      expect(new Set(shades).size).toBe(4);
      for (const shade of palette.gradients[type]) expect(contrast(shade, palette.capsules[type])).toBeGreaterThanOrEqual(2);
    }
  });

  it.each(topics)('%s spreads the Stories shades further apart than the others, so each fill shows', (topic) => {
    const { gradients } = topicPalette(topic);
    const distance = (a: string, b: string) => Math.hypot(...channels(a).map((value, at) => value - channels(b)[at]));
    const gaps = (shades: string[]) => shades.slice(1).map((shade, at) => distance(shades[at], shade));
    expect(Math.min(...gaps(gradients.stories))).toBeGreaterThan(Math.max(...gaps(gradients.breathing)));
  });

  it('lightens the Library Home capsules row by row down the green column and the blue one', () => {
    const green = ['Boundaries', 'BuildingHabits', 'LoveRelationships', 'Stress', 'WorkplaceChallenges'];
    const blue = ['Anxiety', 'Burnout', 'EmotionalIntelligence', 'ManagingWorry', 'Sleep'];
    for (const column of [green, blue]) {
      const shades = column.map((topic) => brightness(topicPalette(topic).home));
      expect(shades).toEqual([...shades].sort((a, b) => a - b));
    }
  });

  it('falls back to the first topic for one it does not know', () => {
    expect(topicPalette('NotATopic')).toBe(TOPIC_PALETTES.Boundaries);
    // A topic can come from a link into the app, and every object answers to these names.
    for (const name of ['constructor', '__proto__', 'toString']) expect(topicPalette(name)).toBe(TOPIC_PALETTES.Boundaries);
  });
});
