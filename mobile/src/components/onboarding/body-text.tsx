// ABOUTME: Onboarding body copy in the lookbook's body face and its light grey-green, a shade below the ivory
// ABOUTME: headings on every screen.

import { Text, type TextProps } from '@/components/shared';
import { cn } from '@/lib/utils';

export function BodyText({ className, ...props }: TextProps) {
  return <Text className={cn('font-body text-[15px] leading-[22px] text-muted', className)} {...props} />;
}
