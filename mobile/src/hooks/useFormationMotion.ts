// ABOUTME: Advances a dot formation's motion on the UI thread: at full pace during playback, a gentle idle otherwise,
// ABOUTME: easing to a stop when it rests or under reduced motion, and crossing to its resting shades once complete.

import { useEffect } from 'react';
import { useFrameCallback, useReducedMotion, useSharedValue, withTiming } from 'react-native-reanimated';

const IDLE_PACE = 0.3;
const MAX_FRAME_SECONDS = 0.05;
const SETTLE_MS = 1500;

export function useFormationMotion(playing: boolean, resting: boolean) {
  const calm = useReducedMotion();
  const seconds = useSharedValue(0);
  const pace = useSharedValue(0);
  const rest = useSharedValue(resting ? 1 : 0);
  const target = calm || resting ? 0 : playing ? 1 : IDLE_PACE;

  useEffect(() => {
    pace.set(withTiming(target, { duration: SETTLE_MS }));
  }, [pace, target]);

  useEffect(() => {
    rest.set(withTiming(resting ? 1 : 0, { duration: SETTLE_MS }));
  }, [rest, resting]);

  useFrameCallback((frame) => {
    const step = Math.min(MAX_FRAME_SECONDS, (frame.timeSincePreviousFrame ?? 0) / 1000) * pace.get();
    if (step > 0) seconds.set(seconds.get() + step);
  });

  return { seconds, rest };
}
