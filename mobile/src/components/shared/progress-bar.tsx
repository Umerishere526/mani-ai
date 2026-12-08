// ABOUTME: A thin line that fills left to right and eases to each level it is given: onboarding's progress under the
// ABOUTME: status bar, and the exercise player's two bars (Phase 2 lookbook, "Onboarding Navigation", "Screen Functionality").

import { useEffect } from 'react';
import { View } from 'react-native';
import Animated, { Easing, useAnimatedStyle, useSharedValue, withTiming } from 'react-native-reanimated';
import { cn } from '@/lib/utils';

export interface ProgressBarProps {
  /** 0 to 1. */
  progress: number;
  accessibilityLabel: string;
  /** A round marker at the end of the fill, as the player's playback bar has. */
  indicator?: boolean;
  /** The fill's colour class; pearl unless given. */
  fillClassName?: string;
  className?: string;
}

export function ProgressBar({ progress, accessibilityLabel, indicator = false, fillClassName = 'bg-pearl', className }: ProgressBarProps) {
  const width = useSharedValue(progress);

  useEffect(() => {
    width.set(withTiming(progress, { duration: 450, easing: Easing.out(Easing.cubic) }));
  }, [progress, width]);

  const fill = useAnimatedStyle(() => ({ width: `${width.get() * 100}%` }));

  return (
    <View
      className={cn('h-[3px] w-full rounded-full bg-pearl/20', indicator ? 'justify-center' : 'overflow-hidden', className)}
      accessibilityRole="progressbar"
      accessibilityLabel={accessibilityLabel}
      accessibilityValue={{ min: 0, max: 100, now: Math.round(progress * 100) }}
    >
      <Animated.View className={cn('h-full items-end justify-center rounded-full', fillClassName)} style={fill}>
        {indicator ? <View className={cn('size-2.5 translate-x-[5px] rounded-full', fillClassName)} /> : null}
      </Animated.View>
    </View>
  );
}
