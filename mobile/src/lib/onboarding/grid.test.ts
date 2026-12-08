// ABOUTME: Holds the grid rules the mockups set: a full row of options spans the screen between the shell's margins
// ABOUTME: whatever the column count, and the rows shade from the supporting green at the top to moss at the bottom.

import { ladderShade, optionWidth } from './grid';

describe('optionWidth', () => {
  it('fills the width between the margins for two or three columns', () => {
    expect(optionWidth(390, 2) * 2 + 12).toBe(390 - 48);
    expect(optionWidth(390, 3) * 3 + 24).toBe(390 - 48);
  });
});

describe('ladderShade', () => {
  it('steps three rows through the family', () => {
    expect([0, 1, 2].map((row) => ladderShade(row, 3))).toEqual(['support', 'tonal', 'moss']);
  });

  it('keeps the two top rows dark on the feeling screen and ends on moss', () => {
    expect([0, 1, 2, 3].map((row) => ladderShade(row, 4))).toEqual(['support', 'support', 'tonal', 'moss']);
  });

  it('gives a single row the darkest shade', () => {
    expect(ladderShade(0, 1)).toBe('support');
  });
});
