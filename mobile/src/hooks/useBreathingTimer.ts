// ABOUTME: Runs the breathing screen's clock on the UI thread: the ring's fill rises evenly from 0 to 1 over the
// ABOUTME: minute, React learns only that it is complete, and `onAdvance` fires after the hold that follows.

import { useEffect, useState } from 'react';
import { Easing, useSharedValue, withTiming } from 'react-native-reanimated';
import { scheduleOnRN } from 'react-native-worklets';
import { BREATH_DURATION_MS, COMPLETE_HOLD_MS } from '@/lib/onboarding/breathing';

export function useBreathingTimer(onAdvance: () => void) {
  const progress = useSharedValue(0);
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
    const timeout = setTimeout(onAdvance, COMPLETE_HOLD_MS);
    return () => clearTimeout(timeout);
  }, [isComplete, onAdvance]);

  return { progress, isComplete };
}
