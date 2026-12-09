// ABOUTME: A screen heading that names mani with Manasa's Roca Two logo and its trademark sign in place of the word,
// ABOUTME: the words around it in the heading serif ("Meet mani", "How mani Helps"), read out as one heading.

import { View } from 'react-native';
import { ManiLogo } from '@/components/shared';
import { cn } from '@/lib/utils';
import { Heading } from './heading';

// The heading's size and the logo's height beside it: the logo's lowercase letters a little shorter than the heading's,
// so the heavier Roca Two sits level with it. A splash's hero line is a step larger.
const SIZE = {
  title: { text: undefined, logo: 28 },
  hero: { text: 'text-[33px] leading-[40px]', logo: 31 },
} as const;

export interface LogoHeadingProps {
  /** The words before the logo. */
  lead?: string;
  /** The words after the logo. */
  tail?: string;
  /** The whole heading as a screen reader says it. */
  accessibilityLabel: string;
  /** A screen heading, or a splash's larger hero line. */
  size?: keyof typeof SIZE;
  className?: string;
}

export function LogoHeading({ lead, tail, accessibilityLabel, size = 'title', className }: LogoHeadingProps) {
  const { text, logo } = SIZE[size];
  return (
    <View className={cn('flex-row items-baseline gap-2.5', className)} accessible accessibilityRole="header" accessibilityLabel={accessibilityLabel}>
      {lead ? <Heading accessibilityRole="text" className={text}>{lead}</Heading> : null}
      <ManiLogo height={logo} />
      {tail ? <Heading accessibilityRole="text" className={text}>{tail}</Heading> : null}
    </View>
  );
}
