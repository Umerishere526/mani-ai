// ABOUTME: The Home screen's personalised greeting in the heading serif ("Welcome back," then the name), shown from the
// ABOUTME: screen's first frame, starting where the first theme chip's straight edge does.

import { Heading } from '@/components/onboarding';
import { THEME_CHIP_END } from './theme-chip';

export interface HomeGreetingProps {
  text: string;
}

export function HomeGreeting({ text }: HomeGreetingProps) {
  return (
    <Heading accessibilityLabel={text.replace('\n', ' ')} style={{ paddingLeft: THEME_CHIP_END }}>
      {text}
    </Heading>
  );
}
