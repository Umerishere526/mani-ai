// ABOUTME: Tests a topic screen's palette: capsule shades distinct and lightening from the topic colour, the
// ABOUTME: background darker than it, and Stress alone leaving its hue for olive.

import { parseRgb, shades, topicPalette } from './library-palette';

const BOUNDARIES = '36, 75, 53';

describe('shades', () => {
  it('returns the asked number of distinct colours, each lighter than the last', () => {
    const list = shades(BOUNDARIES, 6);
    expect(list).toHaveLength(6);
    expect(new Set(list).size).toBe(6);
    const lightness = list.map((hex) => parseRgb(hexToRgb(hex)).l);
    for (let i = 1; i < lightness.length; i += 1) expect(lightness[i]).toBeGreaterThan(lightness[i - 1] ?? 0);
  });

  it('starts from the topic colour itself', () => {
    expect(shades(BOUNDARIES, 3)[0]).toBe('#244B35');
  });

  it('keeps the hue of the topic colour', () => {
    const base = parseRgb(BOUNDARIES).h;
    for (const hex of shades(BOUNDARIES, 6)) expect(Math.abs(parseRgb(hexToRgb(hex)).h - base)).toBeLessThan(2);
  });
});

describe('topicPalette', () => {
  it('sets the background darker than the topic colour', () => {
    const { background } = topicPalette('Boundaries', BOUNDARIES, 6);
    expect(parseRgb(hexToRgb(background)).l).toBeLessThan(parseRgb(BOUNDARIES).l);
  });

  it('turns Stress’s capsules olive while leaving every other topic on its own hue', () => {
    const stress = '71, 114, 87';
    const olive = topicPalette('Stress', stress, 2).capsules[0] ?? '';
    const plain = topicPalette('Sleep', stress, 2).capsules[0] ?? '';
    expect(parseRgb(hexToRgb(olive)).h).toBeLessThan(parseRgb(hexToRgb(plain)).h - 15);
  });
});

function hexToRgb(hex: string): string {
  return [1, 3, 5].map((start) => parseInt(hex.slice(start, start + 2), 16)).join(', ');
}
