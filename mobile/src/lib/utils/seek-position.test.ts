// ABOUTME: A touch on the playback bar picks the matching point of the recording, and a drag past either end stops
// ABOUTME: at the start or the finish.

import { seekPosition } from './seek-position';

describe('seekPosition', () => {
  it('picks the point of the recording under the touch', () => {
    expect(seekPosition(75, 300)).toBe(0.25);
  });

  it('stops at the start or the finish when the drag goes past an end', () => {
    expect(seekPosition(-40, 300)).toBe(0);
    expect(seekPosition(360, 300)).toBe(1);
  });

  it('picks the start before the bar has been laid out', () => {
    expect(seekPosition(20, 0)).toBe(0);
  });
});
