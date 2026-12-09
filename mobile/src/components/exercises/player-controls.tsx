// ABOUTME: The player's controls under the playback bar: 15 seconds back, the round play/pause button, and
// ABOUTME: 15 seconds forward (Phase 2 lookbook, Individual Exercise Screens).

import { Pressable, View } from 'react-native';
import { Text } from '@/components/shared';
import { LIBRARY_TEXT } from '@/lib/library-palette';
import { SkipButton } from './skip-button';
import en from '@/dictionaries/en.json';

// Text presentation selectors keep iOS from drawing the play symbol as a coloured emoji.
const PLAY_GLYPH = '▶︎';
const PAUSE_GLYPH = '❚❚';

export interface PlayerControlsProps {
  isPlaying: boolean;
  onToggle: () => void;
  onRewind: () => void;
  onForward: () => void;
  /** The play/pause button's background: the topic's play-button colour. */
  buttonColor: string;
}

export function PlayerControls({ isPlaying, onToggle, onRewind, onForward, buttonColor }: PlayerControlsProps) {
  return (
    <View className="flex-row items-center justify-center gap-9">
      <SkipButton direction="back" onPress={onRewind} />
      <Pressable
        onPress={onToggle}
        accessibilityRole="button"
        accessibilityLabel={isPlaying ? en.exercises.pauseLabel : en.exercises.playLabel}
        className="size-[52px] items-center justify-center rounded-full active:opacity-90"
        style={{ backgroundColor: buttonColor }}
      >
        <Text className="text-[18px]" style={{ color: LIBRARY_TEXT.title }} importantForAccessibility="no">
          {isPlaying ? PAUSE_GLYPH : PLAY_GLYPH}
        </Text>
      </Pressable>
      <SkipButton direction="forward" onPress={onForward} />
    </View>
  );
}
