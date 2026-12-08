// ABOUTME: Tests the voice level the spirit follows: nothing for silence or an empty slice, rising with loudness,
// ABOUTME: and capped so a loud passage does not blow the spirit out.

import { voiceLevel } from './voice-level';

describe('voiceLevel', () => {
  it('is zero for silence and for a slice with no samples', () => {
    expect(voiceLevel([0, 0, 0, 0])).toBe(0);
    expect(voiceLevel([])).toBe(0);
  });

  it('rises with a quiet voice and caps a loud one', () => {
    expect(voiceLevel([0.1, -0.1, 0.1, -0.1])).toBeCloseTo(0.25);
    expect(voiceLevel([0.9, -0.9, 0.9, -0.9])).toBe(0.6);
  });
});
