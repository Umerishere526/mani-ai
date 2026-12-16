// ABOUTME: A screen heading that names mani with Manasa's Roca Two logo and its trademark sign in place of the word, the
// ABOUTME: words around it in the heading serif, wrapping word by word like text; read out as one heading.

import { View } from 'react-native';
import { ManiLogo } from '@/components/shared';
import { cn } from '@/lib/utils';
import { Heading } from './heading';

// The heading's size and the logo's height beside it: the logo's lowercase letters a little shorter than the heading's,
// so the heavier Roca Two sits level with it, and small enough not to outweigh the words (Manasa, 2026-12-16). A
// splash's hero line is a step larger, a subheading a step smaller.
const SIZE = {
  title: { text: undefined, logo: 24 },
  section: { text: 'text-[22px] leading-[30px]', logo: 18 },
  hero: { text: 'text-[33px] leading-[40px]', logo: 31 },
} as const;

export interface LogoHeadingProps {
  /** The words before the logo. */
  lead?: string;
  /** The words after the logo. */
  tail?: string;
  /** The whole heading as a screen reader says it. */
  accessibilityLabel: string;
  /** A screen heading, a splash's larger hero line, or a subheading. */
  size?: keyof typeof SIZE;
  className?: string;
}

export function LogoHeading({ lead, tail, accessibilityLabel, size = 'title', className }: LogoHeadingProps) {
  const { text, logo } = SIZE[size];
  const word = (value: string, index: number) => (
    <Heading key={`${value}-${index}`} accessibilityRole="text" className={text}>
      {value}
    </Heading>
  );

  return (
    <View className={cn('flex-row flex-wrap items-baseline gap-x-2.5', className)} accessible accessibilityRole="header" accessibilityLabel={accessibilityLabel}>
      {wordsOf(lead).map(word)}
      <ManiLogo height={logo} />
      {wordsOf(tail).map(word)}
    </View>
  );
}

function wordsOf(text: string | undefined): string[] {
  return text?.split(' ').filter((value) => value !== '') ?? [];
}
