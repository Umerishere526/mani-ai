// ABOUTME: Where a touch on the player's playback bar lands in the recording: its share of the bar's width, held to the
// ABOUTME: bar's ends, so a drag past either end stops at the start or the finish.

/** The touch's share of the bar, from 0 at its start to 1 at its end; 0 while the bar has no width yet. */
export function seekPosition(touchX: number, barWidth: number): number {
  if (barWidth <= 0) return 0;
  return Math.min(1, Math.max(0, touchX / barWidth));
}
