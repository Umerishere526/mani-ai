// ABOUTME: The player's controls under the spirit: the elapsed and total time once the recording has started,
// ABOUTME: and the round pearl play/pause button.

import { Pressable, View } from 'react-native';
import { Text } from '@/components/shared';
import { fillTemplate, formatClock } from '@/lib/utils';
import en from '@/dictionaries/en.json';

// Text presentation selectors keep iOS from drawing the play symbol as a coloured emoji.
const PLAY_GLYPH = '▶︎';
const PAUSE_GLYPH = '❚❚';

export interface PlayerControlsProps {
  hasStarted: boolean;
  isPlaying: boolean;
  elapsedSeconds: number;
  totalSeconds: number;
  onToggle: () => void;
}

export function PlayerControls({ hasStarted, isPlaying, elapsedSeconds, totalSeconds, onToggle }: PlayerControlsProps) {
  const elapsed = formatClock(elapsedSeconds);
  const total = formatClock(totalSeconds);

  return (
    <View className="items-center">
      {hasStarted ? (
        <Text
          className="mt-3 text-[15px] tracking-wide text-sage"
          style={{ fontVariant: ['tabular-nums'] }}
          accessibilityLabel={fillTemplate(en.exercises.elapsedOfTotalLabel, { elapsed, total })}
        >
          {`${elapsed} / ${total}`}
        </Text>
      ) : null}
      <Pressable
        onPress={onToggle}
        accessibilityRole="button"
        accessibilityLabel={isPlaying ? en.exercises.pauseLabel : en.exercises.playLabel}
        className="mt-3.5 size-[66px] items-center justify-center rounded-full bg-pearl active:opacity-90"
      >
        <Text className="text-[22px] text-ink" importantForAccessibility="no">
          {isPlaying ? PAUSE_GLYPH : PLAY_GLYPH}
        </Text>
      </Pressable>
    </View>
  );
}
