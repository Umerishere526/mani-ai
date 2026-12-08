// ABOUTME: Sizes and shades the onboarding selection grids: how wide an option is for the columns and gap it shares the
// ABOUTME: screen with, and which tonal green a row takes, darkest at the top (screens 8 and 10).

import { parseHex } from '@/lib/dot-shades';
import { colors } from '@/lib/tokens';

/** The onboarding shell's side padding, each side. */
const SIDE_PADDING = 24;

/** How wide each option is so a full row spans the screen between the shell's margins. */
export function optionWidth(screenWidth: number, columns: number, gap: number): number {
  return Math.floor((screenWidth - SIDE_PADDING * 2 - gap * (columns - 1)) / columns);
}

function between(from: string, to: string, amount: number): string {
  const start = parseHex(from);
  const end = parseHex(to);
  const channels = start.map((value, index) => Math.round(value + ((end[index] ?? value) - value) * amount));
  return `#${channels.map((value) => value.toString(16).padStart(2, '0')).join('')}`.toUpperCase();
}

/**
 * The fill of a row, as the lookbook's mockups shade them: the last row is the accent green and the rows above it step
 * evenly from the supporting green at the top to the lighter tonal green (support, tonal, moss for three rows; support,
 * halfway, tonal, moss for four).
 */
export function ladderShade(row: number, rowCount: number): string {
  if (rowCount <= 1) return colors.support;
  if (row >= rowCount - 1) return colors.moss;
  if (rowCount === 2) return colors.support;
  return between(colors.support, colors.tonal, row / (rowCount - 2));
}
