// ABOUTME: The composition Welcome back and Create an account share: the heading and its intro line, the ways in, and
// ABOUTME: under them the line offering the other screen, with the heading on the same line on every screen that uses it.

import { useState, type ReactNode } from 'react';
import { View } from 'react-native';
import { BodyText, Heading } from '@/components/onboarding';

// An empty line still takes a line's height, which a screen without an intro keeps so its heading lines up.
const NO_BREAK_SPACE = ' ';

export interface AuthLayoutProps {
  title: string;
  /** The line under the heading. A screen without one keeps the line empty, so its heading and the ways in sit where
   * they do on the screens that have one. */
  intro?: string;
  /** The ways in: the providers, the email form, or both. */
  children: ReactNode;
  /** Under the ways in: what offers the other screen. */
  footer: ReactNode;
}

export function AuthLayout({ title, intro, children, footer }: AuthLayoutProps) {
  const [footerHeight, setFooterHeight] = useState(0);

  // The heading, intro and ways in sit as one block a little above the middle of the space they leave, the footer not
  // counted, so screens whose footers differ start their headings on the same line. The footer hangs under the block
  // in the room below it, which grows to hold the footer on a phone too short to fit it there.
  return (
    <View className="flex-1">
      <View style={{ flex: 3 }} />
      <Heading className="text-center">{title}</Heading>
      <BodyText className="mt-1 text-center" aria-hidden={intro === undefined}>
        {intro ?? NO_BREAK_SPACE}
      </BodyText>
      <View className="mt-8">{children}</View>
      <View style={{ flex: 7, minHeight: footerHeight }}>
        <View className="pt-10" onLayout={(event) => setFooterHeight(event.nativeEvent.layout.height)}>
          {footer}
        </View>
      </View>
    </View>
  );
}
