// ABOUTME: Holds the grid rules the mockups set: a row of three spans the screen between the shell's margins, a pair stays
// ABOUTME: a narrower centred pair, and the rows shade from the supporting green at the top to moss at the bottom.

import { colors } from '@/lib/tokens';
import { ladderShade, optionWidth } from './grid';

describe('optionWidth', () => {
  it('keeps a pair of options to about a third of the screen each, so four rows fit under a heading', () => {
    expect(optionWidth(390, 2, 10)).toBe(140);
    expect(optionWidth(390, 2, 10) * 4).toBeLessThan(844 / 1.5);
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
