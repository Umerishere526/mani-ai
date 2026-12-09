// ABOUTME: A screen heading that names mani with Manasa's Roca Two logo and its trademark sign in place of the word,
// ABOUTME: the words around it in the heading serif ("Meet mani", "How mani Helps"), read out as one heading.

import { View } from 'react-native';
import { ManiLogo } from '@/components/shared';
import { cn } from '@/lib/utils';
import { Heading } from './heading';

// The logo's lowercase letters a little shorter than the 30 pt heading's, so the heavier Roca Two sits level with it.
const LOGO_HEIGHT = 28;

export interface LogoHeadingProps {
  /** The words before the logo. */
  lead?: string;
  /** The words after the logo. */
  tail?: string;
  /** The whole heading as a screen reader says it. */
  accessibilityLabel: string;
  className?: string;
}

export function LogoHeading({ lead, tail, accessibilityLabel, className }: LogoHeadingProps) {
  return (
    <View className={cn('flex-row items-baseline gap-2.5', className)} accessible accessibilityRole="header" accessibilityLabel={accessibilityLabel}>
      {lead ? <Heading accessibilityRole="text">{lead}</Heading> : null}
      <ManiLogo height={LOGO_HEIGHT} />
      {tail ? <Heading accessibilityRole="text">{tail}</Heading> : null}
    </View>
  );
}
