// ABOUTME: The lowercase "mani" wordmark in the heading serif, as the top bar and the navigation drawer carry it.
// ABOUTME: Ivory on the green screens.

import { cn } from '@/lib/utils';
import en from '@/dictionaries/en.json';
import { Text } from './text';

export interface WordmarkProps {
  className?: string;
}

export function Wordmark({ className }: WordmarkProps) {
  return (
    <Text className={cn('font-serif text-[22px] text-pearl', className)} accessibilityRole="header">
      {en.onboarding.wordmark}
    </Text>
  );
}
