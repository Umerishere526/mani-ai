// ABOUTME: The Home screen's personalised greeting in the heading serif ("Welcome back," then the name), held invisible
// ABOUTME: until it is known whether the person has chatted before, so the line never flips.

import { Heading } from '@/components/onboarding';
import { cn } from '@/lib/utils';

export interface HomeGreetingProps {
  text: string;
  /** False while the greeting's form is still being decided. */
  known: boolean;
}

export function HomeGreeting({ text, known }: HomeGreetingProps) {
  return (
    <Heading className={cn(!known && 'opacity-0')} accessibilityLabel={text.replace('\n', ' ')}>
      {text}
    </Heading>
  );
}
