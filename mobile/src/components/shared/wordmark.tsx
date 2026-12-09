// ABOUTME: The "mani™" wordmark, as the top bar and the navigation drawer carry it: the one name in the app that wears
// ABOUTME: the trademark sign. Manasa's Roca Two logo, read out as "mani".

import { View } from 'react-native';
import en from '@/dictionaries/en.json';
import { ManiLogo } from './mani-logo';

// Sized so the logo's lowercase letters stand as tall as the top bar's 22 pt name did.
const WORDMARK_HEIGHT = 26;

export interface WordmarkProps {
  className?: string;
}

export function Wordmark({ className }: WordmarkProps) {
  return (
    <View className={className} accessible accessibilityRole="header" accessibilityLabel={en.onboarding.wordmark}>
      <ManiLogo height={WORDMARK_HEIGHT} />
    </View>
  );
}
