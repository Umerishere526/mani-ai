// ABOUTME: Holds the grid rules the mockups set: a row of three spans the screen between the shell's margins, a pair stays
// ABOUTME: a narrower centred pair, and the rows shade from the supporting green at the top to moss at the bottom.

import { colors } from '@/lib/tokens';
import { ladderShade, optionWidth, TILE_ASPECT } from './grid';

describe('optionWidth', () => {
  it('keeps a pair of options to about a third of the screen each, so four rows fit under a heading', () => {
    expect(optionWidth(390, 2, 10)).toBe(140);
    expect(optionWidth(390, 2, 10) * 4).toBeLessThan(844 / 1.5);
  });

  it('shrinks the options until every row fits the height the grid has, keeping the width-based size as the most', () => {
    // A 393-point iPhone leaves the feeling grid about 470 points between its heading and Continue.
    const fitted = optionWidth(393, 2, 10, { height: 470, rows: 4, aspect: 1 });
    expect(fitted * 4 + 10 * 3).toBeLessThanOrEqual(470);
    expect(optionWidth(393, 2, 10, { height: 2000, rows: 4, aspect: 1 })).toBe(optionWidth(393, 2, 10));
    expect(optionWidth(393, 2, 10, { height: 300, rows: 3, aspect: TILE_ASPECT }) * TILE_ASPECT * 3 + 20).toBeLessThanOrEqual(300);
  });

  it('fills the width between the margins for three columns, to the whole point below', () => {
    const threeAcross = optionWidth(390, 3, 16) * 3 + 32;
    expect(threeAcross).toBeLessThanOrEqual(390 - 48);
    expect(threeAcross).toBeGreaterThan(390 - 48 - 3);
  });
});

describe('ladderShade', () => {
  it('steps three rows through the family', () => {
    expect([0, 1, 2].map((row) => ladderShade(row, 3))).toEqual([colors.support, colors.tonal, colors.moss]);
  });

  it('puts the halfway green between support and tonal on the feeling screen, as its mockup does', () => {
    expect([0, 1, 2, 3].map((row) => ladderShade(row, 4))).toEqual([colors.support, '#244733', colors.tonal, colors.moss]);
  });

  it('gives a single row the darkest shade', () => {
    expect(ladderShade(0, 1)).toBe(colors.support);
  });
});
