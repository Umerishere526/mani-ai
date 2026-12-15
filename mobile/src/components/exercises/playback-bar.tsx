// ABOUTME: The player's playback bar: a thin line with a round marker that follows the recording, dragged or tapped to
// ABOUTME: pick where it plays from, before or during playback, and the elapsed and total time at its ends in Avenir 10.

import { useState } from 'react';
import { View, type GestureResponderEvent } from 'react-native';
import { ProgressBar, Text } from '@/components/shared';
import { LIBRARY_TEXT } from '@/lib/library-palette';
import { fillTemplate, formatClock, seekPosition } from '@/lib/utils';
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
  /** Called with the point, 0 to 1, where they let go of the bar. */
  onSeek: (position: number) => void;
}

export function PlaybackBar({ progress, elapsedSeconds, totalSeconds, color, timerColor, onSeek }: PlaybackBarProps) {
  const [width, setWidth] = useState(0);
  // Where the finger is while they drag, shown in place of the recording's own progress until they let go.
  const [dragged, setDragged] = useState<number | null>(null);
  const shown = dragged ?? progress;
  const elapsed = formatClock(dragged === null ? elapsedSeconds : dragged * totalSeconds);
  const total = formatClock(totalSeconds);
  const follow = (event: GestureResponderEvent) => setDragged(seekPosition(event.nativeEvent.locationX, width));
  const release = (event: GestureResponderEvent) => {
    onSeek(seekPosition(event.nativeEvent.locationX, width));
    setDragged(null);
  };

  return (
    <View className="w-full">
      <View
        className="-my-3 py-3"
        onLayout={(event) => setWidth(event.nativeEvent.layout.width)}
        onStartShouldSetResponder={() => true}
        onMoveShouldSetResponder={() => true}
        onResponderTerminationRequest={() => false}
        onResponderGrant={follow}
        onResponderMove={follow}
        onResponderRelease={release}
        onResponderTerminate={() => setDragged(null)}
      >
        <ProgressBar progress={shown} indicator fillColor={color} trackColor={LIBRARY_TEXT.track} accessibilityLabel={en.exercises.playbackProgressLabel} />
      </View>
      <View className="mt-2 flex-row justify-between" accessible accessibilityLabel={fillTemplate(en.exercises.elapsedOfTotalLabel, { elapsed, total })}>
        <Text className="font-body text-[10px]" style={{ color: timerColor, fontVariant: ['tabular-nums'] }}>{elapsed}</Text>
        <Text className="font-body text-[10px]" style={{ color: timerColor, fontVariant: ['tabular-nums'] }}>{total}</Text>
      </View>
    </View>
  );
}
