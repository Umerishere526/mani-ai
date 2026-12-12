// ABOUTME: The "Skip" under the breathing ring: a quiet underlined word that leaves the exercise at once, since the
// ABOUTME: breath is optional.

import { Pressable } from 'react-native';
import en from '@/dictionaries/en.json';
import { Text } from '@/components/shared';

export interface SkipBreathButtonProps {
  onPress: () => void;
}

export function SkipBreathButton({ onPress }: SkipBreathButtonProps) {
  return (
    <Pressable
      onPress={onPress}
      className="min-h-11 min-w-11 items-center justify-center px-4 active:opacity-70"
      hitSlop={8}
      accessibilityRole="button"
      accessibilityLabel={en.onboarding.breath.skipLabel}
    >
      <Text className="font-body text-[17px] text-pearl underline">{en.onboarding.breath.skip}</Text>
    </Pressable>
  );
}
