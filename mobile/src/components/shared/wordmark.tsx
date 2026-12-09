// ABOUTME: The lowercase "mani™" wordmark, as the top bar and the navigation drawer carry it: the one name in the app
// ABOUTME: that wears the trademark sign, small beside it. Ivory on the green screens.

import { cn } from '@/lib/utils';
import en from '@/dictionaries/en.json';
import { Text } from './text';

export interface WordmarkProps {
  className?: string;
}

export function Wordmark({ className }: WordmarkProps) {
  return (
    <Text className={cn('font-serif text-[22px] text-pearl', className)} accessibilityRole="header" accessibilityLabel={en.onboarding.wordmark}>
      {en.onboarding.wordmark}
      <Text className="font-body text-[10px] text-pearl">{en.onboarding.trademark}</Text>
    </Text>
  );
}
