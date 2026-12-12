// ABOUTME: Runs the breathing screen's clock on the UI thread: the ring's fill rises evenly from 0 to 1 over its duration,
// ABOUTME: React learns only that it is complete, the content fades out over the hold's end, then `onAdvance` fires.

import { useEffect, useState } from 'react';
import { Easing, useSharedValue, withTiming } from 'react-native-reanimated';
import { scheduleOnRN } from 'react-native-worklets';
import { BREATH_DURATION_MS, COMPLETE_HOLD_MS, LEAVE_MS } from '@/lib/onboarding/breathing';

export function useBreathingTimer(onAdvance: () => void) {
  const progress = useSharedValue(0);
  const opacity = useSharedValue(1);
  const [isComplete, setIsComplete] = useState(false);

  useEffect(() => {
    progress.set(
      withTiming(1, { duration: BREATH_DURATION_MS, easing: Easing.linear }, (finished) => {
        if (finished) scheduleOnRN(setIsComplete, true);
      }),
    );
  }, [progress]);

  useEffect(() => {
    if (!isComplete) return;
    const leave = setTimeout(() => opacity.set(withTiming(0, { duration: LEAVE_MS })), COMPLETE_HOLD_MS - LEAVE_MS);
    const advance = setTimeout(onAdvance, COMPLETE_HOLD_MS);
    return () => {
      clearTimeout(leave);
      clearTimeout(advance);
    };
  }, [isComplete, onAdvance, opacity]);

  return { progress, opacity, isComplete };
}
