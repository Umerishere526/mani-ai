// ABOUTME: Holds the dot colours to the lookbook: the type's dot colour while moving, a dot's place among the topic's
// ABOUTME: four shades, and exactly those four shades once the formation rests.

import { RESTING_SHADES, dotColour, parseHex, restingShade, toneColour } from './dot-shades';
import { topicPalette } from './library-palette';

const palette = topicPalette('Boundaries');
const MOVING = parseHex(palette.dots.breathing);
const GRADIENT = palette.gradients.breathing.map(parseHex);

describe('dotColour', () => {
  it('draws every moving dot in the type’s dot colour', () => {
    for (const shade of [0, 0.4, 1]) expect(dotColour(MOVING, GRADIENT, shade, 0)).toEqual(MOVING);
  });

  it('settles every dot into one of the topic’s four shades', () => {
    const shades = new Set<string>();
    for (let i = 0; i <= 100; i++) shades.add(dotColour(MOVING, GRADIENT, i / 100, 1).join(','));
    expect(shades.size).toBe(RESTING_SHADES);
    expect([...shades].sort()).toEqual(GRADIENT.map((rgb) => rgb.join(',')).sort());
  });

  it('crosses from the dot colour to the resting shade as the formation settles', () => {
    const halfway = dotColour(MOVING, GRADIENT, 0, 0.5);
    expect(halfway[1]).toBeCloseTo((MOVING[1] + (GRADIENT[0]?.[1] ?? 0)) / 2);
  });
});

describe('toneColour', () => {
  it('gives each of the four shades at its own place and passes evenly between neighbours', () => {
    GRADIENT.forEach((rgb, at) => expect(toneColour(GRADIENT, at)).toEqual(rgb));
    expect(toneColour(GRADIENT, 1.5)[1]).toBeCloseTo((GRADIENT[1][1] + GRADIENT[2][1]) / 2);
    expect(toneColour(GRADIENT, 7)).toEqual(GRADIENT[3]);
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
