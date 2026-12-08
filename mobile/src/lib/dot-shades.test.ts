// ABOUTME: Holds the dot shades to the lookbook: an ombré from a lighter to a darker tint of the topic's colour, and
// ABOUTME: exactly four monochromatic shades once the formation rests.

import { RESTING_SHADES, dotColour, parseRgb, restingShade, shadeOf } from './dot-shades';

const GREEN = parseRgb('132, 179, 152');

function luminance([r, g, b]: [number, number, number]): number {
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

describe('shadeOf', () => {
  it('runs from a lighter tint of the colour to a darker one, both still green', () => {
    const lightest = shadeOf(GREEN, 0);
    const darkest = shadeOf(GREEN, 1);
    expect(luminance(lightest)).toBeGreaterThan(luminance(GREEN));
    expect(luminance(darkest)).toBeLessThan(luminance(GREEN));
    expect(lightest[1]).toBeGreaterThan(lightest[0]);
    expect(darkest[1]).toBeGreaterThan(darkest[0]);
  });
});

describe('dotColour at rest', () => {
  it('settles every dot into one of four shades', () => {
    const shades = new Set<string>();
    for (let i = 0; i <= 100; i++) shades.add(dotColour(GREEN, i / 100, 1).map(Math.round).join(','));
    expect(shades.size).toBe(RESTING_SHADES);
  });

  it('keeps the ombré while moving and moves toward the ladder as the formation settles', () => {
    const shades = new Set<string>();
    for (let i = 0; i <= 10; i++) shades.add(dotColour(GREEN, i / 10, 0).map(Math.round).join(','));
    expect(shades.size).toBe(11);
    const moving = dotColour(GREEN, 0.3, 0);
    const settled = dotColour(GREEN, 0.3, 1);
    const halfway = dotColour(GREEN, 0.3, 0.5);
    expect(halfway[1]).toBeCloseTo((moving[1] + settled[1]) / 2);
  });
});

describe('restingShade', () => {
  it('maps the ombré onto four evenly spaced steps with the darkest at the top', () => {
    expect(restingShade(0)).toBe(0);
    expect(restingShade(0.3)).toBeCloseTo(1 / 3);
    expect(restingShade(1)).toBe(1);
  });
});
