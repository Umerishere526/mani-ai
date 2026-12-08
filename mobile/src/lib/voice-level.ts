// ABOUTME: How loud the guide's voice is in one slice of the recording, from its raw samples: the spirit swells and
// ABOUTME: brightens with it. 0 is silence; speech peaks at the 0.6 cap.

const MAX_LEVEL = 0.6;
const GAIN = 2.5;

/** The slice's loudness (root mean square of samples between -1 and 1), scaled and capped as the spirit uses it. */
export function voiceLevel(frames: number[]): number {
  if (frames.length === 0) return 0;
  let sumOfSquares = 0;
  for (const frame of frames) sumOfSquares += frame * frame;
  return Math.min(MAX_LEVEL, Math.sqrt(sumOfSquares / frames.length) * GAIN);
}
