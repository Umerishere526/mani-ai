// ABOUTME: The player's playback bar: a thin line with a round marker that follows the recording, and the elapsed
// ABOUTME: and total time at its ends in Avenir 10 (Phase 2 lookbook, Individual Exercise Screens).

import { View } from 'react-native';
import { ProgressBar, Text } from '@/components/shared';
import { LIBRARY_TEXT } from '@/lib/library-palette';
import { fillTemplate, formatClock } from '@/lib/utils';
import en from '@/dictionaries/en.json';

export interface PlaybackBarProps {
  /** 0 to 1. */
  progress: number;
  elapsedSeconds: number;
  totalSeconds: number;
  /** The fill and its marker: the topic's accent. */
  color: string;
  /** The elapsed and total time: the topic's timer colour. */
  timerColor: string;
}

export function PlaybackBar({ progress, elapsedSeconds, totalSeconds, color, timerColor }: PlaybackBarProps) {
  const elapsed = formatClock(elapsedSeconds);
  const total = formatClock(totalSeconds);

  return (
    <View className="w-full">
      <ProgressBar progress={progress} indicator fillColor={color} trackColor={LIBRARY_TEXT.track} accessibilityLabel={en.exercises.playbackProgressLabel} />
      <View className="mt-2 flex-row justify-between" accessible accessibilityLabel={fillTemplate(en.exercises.elapsedOfTotalLabel, { elapsed, total })}>
        <Text className="font-body text-[10px]" style={{ color: timerColor, fontVariant: ['tabular-nums'] }}>{elapsed}</Text>
        <Text className="font-body text-[10px]" style={{ color: timerColor, fontVariant: ['tabular-nums'] }}>{total}</Text>
      </View>
    </View>
  );
}
