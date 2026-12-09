// ABOUTME: The lowercase "mani™" wordmark, as the top bar and the navigation drawer carry it: the one name in the app
// ABOUTME: that wears the trademark sign, small and raised at its top right. Ivory on the green screens.

import { View } from 'react-native';
import { cn } from '@/lib/utils';
import en from '@/dictionaries/en.json';
import { Text } from './text';

export interface WordmarkProps {
  className?: string;
}

export function Wordmark({ className }: WordmarkProps) {
  return (
    <View className={cn('flex-row items-start', className)} accessible accessibilityRole="header" accessibilityLabel={en.onboarding.wordmark}>
      <Text className="font-serif text-[22px] leading-[28px] text-pearl">{en.onboarding.wordmark}</Text>
      <Text className="ml-[1px] mt-[3px] font-body text-[7px] leading-[8px] text-pearl">{en.onboarding.trademark}</Text>
    </View>
  );
}
