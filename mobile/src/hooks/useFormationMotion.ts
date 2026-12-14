// ABOUTME: Advances a dot formation's motion on the UI thread: at full pace during playback, a gentle idle otherwise,
// ABOUTME: easing to a stop when it rests, building itself again once told to, still and formed under reduced motion.

import { useEffect } from 'react';
import { useFrameCallback, useReducedMotion, useSharedValue, withTiming } from 'react-native-reanimated';
import { FORMED_SECONDS } from '@/lib/dot-formations';

const IDLE_PACE = 0.3;
const MAX_FRAME_SECONDS = 0.05;
const SETTLE_MS = 1500;

/**
 * `building` restarts the formation's build and its motion (the Stories spiral drawing itself, the Movement lines
 * coming in one by one) each time it turns true; otherwise the formation shows fully formed.
 */
export function useFormationMotion(playing: boolean, resting: boolean, building: boolean) {
  const calm = useReducedMotion();
  const seconds = useSharedValue(0);
  const built = useSharedValue(FORMED_SECONDS);
  const pace = useSharedValue(0);
  const rest = useSharedValue(resting ? 1 : 0);
  const target = calm || resting ? 0 : playing ? 1 : IDLE_PACE;

  useEffect(() => {
    pace.set(withTiming(target, { duration: SETTLE_MS }));
  }, [pace, target]);

  useEffect(() => {
    rest.set(withTiming(resting ? 1 : 0, { duration: SETTLE_MS }));
  }, [rest, resting]);

  // Its motion starts again with the build, so what follows the build (the Stories recolouring, the light along the
  // Movement lines) starts after it.
  useEffect(() => {
    if (!building || calm) return;
    built.set(0);
    seconds.set(0);
  }, [built, seconds, building, calm]);

  useFrameCallback((frame) => {
    const step = Math.min(MAX_FRAME_SECONDS, (frame.timeSincePreviousFrame ?? 0) / 1000) * pace.get();
    if (step <= 0) return;
    seconds.set(seconds.get() + step);
    if (built.get() < FORMED_SECONDS) built.set(Math.min(FORMED_SECONDS, built.get() + step));
  });

  return { seconds, built, rest };
}
