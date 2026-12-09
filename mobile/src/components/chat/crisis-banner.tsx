// ABOUTME: Replaces ChatInputBar while the person's chat is paused: tapping it reopens the crisis
// ABOUTME: screen with the helplines instead of letting them keep typing.

import { Pressable } from 'react-native';
import en from '@/dictionaries/en.json';
import { Text } from '@/components/shared';

export interface CrisisBannerProps {
  onPress: () => void;
}

export function CrisisBanner({ onPress }: CrisisBannerProps) {
  return (
    <Pressable
      onPress={onPress}
      className="items-center justify-center border-t border-pearl/10 bg-support px-5 py-6 active:bg-tonal"
      accessibilityRole="button"
      accessibilityLabel={en.chat.crisisBannerLabel}
      accessibilityHint={en.chat.crisisBannerHint}
    >
      <Text className="text-center font-body text-[15px] leading-[22px] text-pearl">{en.chat.crisisBannerText}</Text>
    </Pressable>
  );
}
