// ABOUTME: The thin line under the status bar that fills left to right through onboarding and eases to the
// ABOUTME: level of whichever screen is open, forward or back (Phase 2 lookbook, "Onboarding Navigation").

import { useEffect } from 'react';
import { View } from 'react-native';
import Animated, { Easing, useAnimatedStyle, useSharedValue, withTiming } from 'react-native-reanimated';
import en from '@/dictionaries/en.json';

export interface ProgressBarProps {
  /** 0 to 1. */
  progress: number;
}

export function ProgressBar({ progress }: ProgressBarProps) {
  const width = useSharedValue(progress);

  useEffect(() => {
    width.set(withTiming(progress, { duration: 450, easing: Easing.out(Easing.cubic) }));
  }, [progress, width]);

  const fill = useAnimatedStyle(() => ({ width: `${width.get() * 100}%` }));

  return (
    <View
      className="h-[3px] w-full overflow-hidden rounded-full bg-pearl/20"
      accessibilityRole="progressbar"
      accessibilityLabel={en.onboarding.progressLabel}
      accessibilityValue={{ min: 0, max: 100, now: Math.round(progress * 100) }}
    >
      <Animated.View className="h-full rounded-full bg-pearl" style={fill} />
    </View>
  );
}
