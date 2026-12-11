// ABOUTME: The "mani™" wordmark, as the top bar and the navigation drawer carry it: the one name in the app that wears
// ABOUTME: the trademark sign. Manasa's Roca Two logo, read out as "mani".

import { View } from 'react-native';
import en from '@/dictionaries/en.json';
import { ManiLogo } from './mani-logo';

// A touch smaller than the mockup's top-left name, since Roca Two is heavier than the face it was drawn in.
const WORDMARK_HEIGHT = 20;
// The logo's lowercase letters sit low in its box, under the dot and the ™; raised by this much their bottom lines up
// with the bottom of the menu icon beside them, as Manasa asked.
const LETTERS_ON_MENU = { transform: [{ translateY: -WORDMARK_HEIGHT * 0.115 }] } as const;

export interface WordmarkProps {
  className?: string;
}

export function Wordmark({ className }: WordmarkProps) {
  return (
    <View className={className} accessible accessibilityRole="header" accessibilityLabel={en.onboarding.wordmark}>
      <View style={LETTERS_ON_MENU}>
        <ManiLogo height={WORDMARK_HEIGHT} />
      </View>
    </View>
  );
}
