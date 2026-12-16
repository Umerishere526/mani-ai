// ABOUTME: The composition Welcome back and Create an account share: the heading and its intro line, the ways in, and
// ABOUTME: under them the line offering the other screen, with the heading on the same line on every screen that uses it.

import type { ReactNode } from 'react';
import { useWindowDimensions, View } from 'react-native';
import { BodyText, Heading } from '@/components/onboarding';

/** Where the heading starts: a share of the screen's height alone, so nothing below it (a taller footer on Create an
 * account, a phone too short for it) can move it (Manasa, 2026-12-16). */
const HEADING_TOP_OF_SCREEN = 0.14;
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
  const { height } = useWindowDimensions();

  // The heading, intro and ways in sit the same distance down on every screen that uses this; the footer follows
  // them, and a footer taller than the room left scrolls with the page.
  return (
    <View className="flex-1">
      <View style={{ height: height * HEADING_TOP_OF_SCREEN }} />
      <Heading className="text-center">{title}</Heading>
      <BodyText className="mt-1 text-center" aria-hidden={intro === undefined}>
        {intro ?? NO_BREAK_SPACE}
      </BodyText>
      <View className="mt-8">{children}</View>
      <View className="pb-8 pt-10">{footer}</View>
    </View>
  );
}
