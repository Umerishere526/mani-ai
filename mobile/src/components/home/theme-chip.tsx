// ABOUTME: One small capsule in the Home screen's "What's on your mind?" row: a theme the person can open a chat
// ABOUTME: about, a faint ivory pill with the theme's name in Avenir Bold.

import * as Haptics from 'expo-haptics';
import { Pressable } from 'react-native';
import en from '@/dictionaries/en.json';
import { Text } from '@/components/shared';

/** A chip's height, set in points so the phone and the web preview agree (NativeWind's rem differs between them). */
const CHIP_HEIGHT = 38;
/** How far in from a chip's left its straight edge starts: its rounded end's radius, half its height. */
export const THEME_CHIP_END = CHIP_HEIGHT / 2;
const CHIP_SIZE = { minHeight: CHIP_HEIGHT } as const;

export interface ThemeChipProps {
  theme: string;
  onPress: (theme: string) => void;
}

export function ThemeChip({ theme, onPress }: ThemeChipProps) {
  return (
    <Pressable
      onPress={() => {
        Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
        onPress(theme);
      }}
      accessibilityRole="button"
      accessibilityLabel={theme}
      accessibilityHint={en.home.themeHint}
      className="justify-center rounded-full border border-outline bg-pearl/10 px-3.5 active:bg-pressed"
      style={CHIP_SIZE}
    >
      <Text className="font-body text-[12px] font-bold text-pearl">{theme}</Text>
    </Pressable>
  );
}
