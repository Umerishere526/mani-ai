// ABOUTME: The exercise player's round back button, pinned to the top left under the status bar,
// ABOUTME: returning to the library screen the person came from.

import { Pressable } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Feather } from '@react-native-vector-icons/feather';
import { colors } from '@/lib/tokens';
import en from '@/dictionaries/en.json';

export interface PlayerBackButtonProps {
  onPress: () => void;
}

export function PlayerBackButton({ onPress }: PlayerBackButtonProps) {
  const insets = useSafeAreaInsets();
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityLabel={en.exercises.backToLibraryLabel}
      hitSlop={8}
      className="absolute left-4 z-10 size-11 items-center justify-center rounded-full border border-pearl/20 active:opacity-70"
      style={{ top: insets.top + 8 }}
    >
      <Feather name="arrow-left" size={20} color={colors.pearl} />
    </Pressable>
  );
}
