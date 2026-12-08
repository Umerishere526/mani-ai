// ABOUTME: One tappable way to reach help (call 988, text 988, call 911, the helpline directory), opening the
// ABOUTME: phone, messages or browser with a tel:, sms: or https: link.

import { Linking, Pressable } from 'react-native';
import en from '@/dictionaries/en.json';
import { cn } from '@/lib/utils';
import { Text } from '@/components/shared';

export interface CrisisHelpLinkProps {
  label: string;
  url: string;
  prominent?: boolean;
  /** The Get Help screen's small outlined capsule, sized to its word rather than filling the row. */
  compact?: boolean;
  /** What a screen reader says when the label alone (Call, Text) does not say whom. */
  accessibilityLabel?: string;
}

export function CrisisHelpLink({ label, url, prominent = false, compact = false, accessibilityLabel = label }: CrisisHelpLinkProps) {
  // A device that cannot call or text (a tablet, a simulator) rejects the link; the number stays on screen to dial.
  const open = () => Linking.openURL(url).catch(() => undefined);

  return (
    <Pressable
      onPress={open}
      className={cn(
        'items-center justify-center rounded-full active:opacity-80',
        compact ? 'h-8 min-w-[72px] border border-pearl/70 px-4' : 'min-h-11 flex-1 px-4 py-3',
        !compact && (prominent ? 'bg-secondary-500' : 'border border-secondary-500/60'),
      )}
      accessibilityRole="link"
      accessibilityLabel={accessibilityLabel}
      accessibilityHint={en.crisis.help.linkHint}
    >
      <Text
        className={cn(
          'text-center',
          compact ? 'font-body text-[12px] text-pearl' : prominent ? 'font-sans-semibold text-base text-primary-700' : 'font-sans-semibold text-base text-secondary-500',
        )}
      >
        {label}
      </Text>
    </Pressable>
  );
}
