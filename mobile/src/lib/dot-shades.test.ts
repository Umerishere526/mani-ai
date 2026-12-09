// ABOUTME: Holds the dot colours to the lookbook: the type's dot colour while moving, and exactly the topic's four
// ABOUTME: completion shades once the formation rests.

import { RESTING_SHADES, dotColour, parseHex, restingShade } from './dot-shades';
import { topicPalette } from './library-palette';

const palette = topicPalette('Boundaries');
const MOVING = parseHex(palette.dots.breathing);
const COMPLETION = palette.completion.breathing.map(parseHex);

describe('dotColour', () => {
  it('draws every moving dot in the type’s dot colour', () => {
    for (const shade of [0, 0.4, 1]) expect(dotColour(MOVING, COMPLETION, shade, 0)).toEqual(MOVING);
  });

  it('settles every dot into one of the topic’s four completion shades', () => {
    const shades = new Set<string>();
    for (let i = 0; i <= 100; i++) shades.add(dotColour(MOVING, COMPLETION, i / 100, 1).join(','));
    expect(shades.size).toBe(RESTING_SHADES);
    expect([...shades].sort()).toEqual(COMPLETION.map((rgb) => rgb.join(',')).sort());
  });

  it('crosses from the dot colour to the resting shade as the formation settles', () => {
    const halfway = dotColour(MOVING, COMPLETION, 0, 0.5);
    expect(halfway[1]).toBeCloseTo((MOVING[1] + (COMPLETION[0]?.[1] ?? 0)) / 2);
  });
});

describe('restingShade', () => {
  it('maps the lightest dots to the first shade and the darkest to the last', () => {
    expect(restingShade(0)).toBe(0);
    expect(restingShade(0.3)).toBe(1);
    expect(restingShade(1)).toBe(RESTING_SHADES - 1);
  });
});

describe('parseHex', () => {
  it('reads the colour channels and ignores alpha', () => {
    expect(parseHex('#99CFAA')).toEqual([153, 207, 170]);
    expect(parseHex('#FFFFFF30')).toEqual([255, 255, 255]);
  });
});
