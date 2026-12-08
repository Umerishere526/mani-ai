// ABOUTME: The player's playback bar: a thin line with a round marker that follows the recording, and the elapsed
// ABOUTME: and total time at its ends in Avenir 10 (Phase 2 lookbook, Individual Exercise Screens).

import { View } from 'react-native';
import { ProgressBar, Text } from '@/components/shared';
import { fillTemplate, formatClock } from '@/lib/utils';
import en from '@/dictionaries/en.json';

export interface PlaybackBarProps {
  /** 0 to 1. */
  progress: number;
  elapsedSeconds: number;
  totalSeconds: number;
}

export function PlaybackBar({ progress, elapsedSeconds, totalSeconds }: PlaybackBarProps) {
  const elapsed = formatClock(elapsedSeconds);
  const total = formatClock(totalSeconds);

  return (
    <View className="w-full">
      <ProgressBar progress={progress} indicator fillClassName="bg-primary-200" accessibilityLabel={en.exercises.playbackProgressLabel} />
      <View className="mt-2 flex-row justify-between" accessible accessibilityLabel={fillTemplate(en.exercises.elapsedOfTotalLabel, { elapsed, total })}>
        <Text className="font-body text-[10px] text-mist" style={{ fontVariant: ['tabular-nums'] }}>{elapsed}</Text>
        <Text className="font-body text-[10px] text-mist" style={{ fontVariant: ['tabular-nums'] }}>{total}</Text>
      </View>
    </View>
  );
}
