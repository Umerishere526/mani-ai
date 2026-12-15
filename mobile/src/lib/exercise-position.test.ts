// ABOUTME: An exercise opened again picks up where it was left, starts over when they had barely begun or nearly
// ABOUTME: finished, and forgets the place once finished; a damaged record on the device is read as none.

import { parsePositions, startingPoint, withPosition } from './exercise-position';

describe('startingPoint', () => {
  it('picks up where it was left', () => {
    expect(startingPoint(130, 300)).toBe(130);
  });

  it('starts over when they had barely begun, nearly finished, or never played it', () => {
    expect(startingPoint(3, 300)).toBe(0);
    expect(startingPoint(295, 300)).toBe(0);
    expect(startingPoint(null, 300)).toBe(0);
  });
});

describe('the positions kept on the device', () => {
  it('keeps each exercise its own place and forgets one once it is finished', () => {
    const kept = withPosition(withPosition({}, 'calm', 130), 'sleep', 40);
    expect(kept).toEqual({ calm: 130, sleep: 40 });
    expect(withPosition(kept, 'calm', null)).toEqual({ sleep: 40 });
  });

  it('reads a damaged record as none', () => {
    expect(parsePositions('not json')).toEqual({});
    expect(parsePositions('[1, 2]')).toEqual({});
    expect(parsePositions(JSON.stringify({ calm: 130, bad: 'x' }))).toEqual({ calm: 130 });
  });
});
