// ABOUTME: Holds the grid rules the mockups set: a full row of options spans the screen between the shell's margins
// ABOUTME: whatever the column count and gap, and the rows shade from the supporting green at the top to moss at the bottom.

import { colors } from '@/lib/tokens';
import { ladderShade, optionWidth } from './grid';

describe('optionWidth', () => {
  it('fills the width between the margins for two or three columns, to the whole point below', () => {
    expect(optionWidth(390, 2, 12) * 2 + 12).toBe(390 - 48);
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
