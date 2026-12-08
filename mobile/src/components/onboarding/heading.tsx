// ABOUTME: An onboarding screen's heading in the lookbook's serif, ivory on green. Subheadings are the same
// ABOUTME: face a size down. Body copy is the sibling BodyText, never white under a white heading.

import { Text, type TextProps } from '@/components/shared';
import { cn } from '@/lib/utils';

export interface HeadingProps extends TextProps {
  level?: 1 | 2;
}

export function Heading({ level = 1, className, ...props }: HeadingProps) {
  return (
    <Text
      accessibilityRole="header"
      className={cn('font-serif text-pearl', level === 1 ? 'text-[26px] leading-[34px]' : 'text-[20px] leading-[28px]', className)}
      {...props}
    />
  );
}
