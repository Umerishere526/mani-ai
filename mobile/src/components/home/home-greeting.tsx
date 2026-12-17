// ABOUTME: The Home screen's personalised greeting in the heading serif ("Welcome back," then the name), shown from the
// ABOUTME: screen's first frame, on the first theme chip's outer left edge.

import { Heading } from '@/components/onboarding';

export interface HomeGreetingProps {
  text: string;
}

export function HomeGreeting({ text }: HomeGreetingProps) {
  return (
    <Heading accessibilityLabel={text.replace('\n', ' ')}>
      {text}
    </Heading>
  );
}
