// ABOUTME: Sizes and shades the onboarding selection grids: how wide an option is for the columns it shares the
// ABOUTME: screen with, and which of the lookbook's tonal greens a row takes, darkest at the top (screens 8 and 10).

/** The onboarding shell's side padding, each side. */
const SIDE_PADDING = 24;
/** The space between options in a row and between rows (the grid's gap-3). */
const OPTION_GAP = 12;

/** The tonal family the rows step through, top row first. */
export const LADDER_SHADES = ['support', 'tonal', 'moss'] as const;
export type LadderShade = (typeof LADDER_SHADES)[number];

/** How wide each option is so a full row spans the screen between the shell's margins. */
export function optionWidth(screenWidth: number, columns: number): number {
  return Math.floor((screenWidth - SIDE_PADDING * 2 - OPTION_GAP * (columns - 1)) / columns);
}

/** The shade of a row: the darkest at the top, the accent green on the last row, the middle rows in between. */
export function ladderShade(row: number, rowCount: number): LadderShade {
  if (rowCount <= 1) return LADDER_SHADES[0];
  const index = Math.floor((row * (LADDER_SHADES.length - 1)) / (rowCount - 1));
  return LADDER_SHADES[index] ?? LADDER_SHADES[0];
}
