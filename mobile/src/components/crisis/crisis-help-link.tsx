// ABOUTME: One tappable way to reach help (call 988, text 988, call 911, the helpline directory), opening the
// ABOUTME: phone, messages or browser with a tel:, sms: or https: link.

import { Linking, Pressable } from 'react-native';
import en from '@/dictionaries/en.json';
import { cn } from '@/lib/utils';
import { Text } from '@/components/shared';

export interface CrisisHelpLinkProps {
  label: string;
  url: string;
  /** The Get Help screen's small filled capsule, sized to its word rather than filling the row. */
  compact?: boolean;
  /** What a screen reader says when the label alone (Call, Text) does not say whom. */
  accessibilityLabel?: string;
}

export function CrisisHelpLink({ label, url, compact = false, accessibilityLabel = label }: CrisisHelpLinkProps) {
  // A device that cannot call or text (a tablet, a simulator) rejects the link; the number stays on screen to dial.
  const open = () => Linking.openURL(url).catch(() => undefined);

  return (
    <Pressable
      onPress={open}
      className={cn(
        'items-center justify-center rounded-full active:opacity-80',
        // The full-size capsules take the green of the Get help now and Library buttons beside them (Manasa, 2026-12-16).
        compact ? 'h-8 min-w-[72px] bg-tonal px-4' : 'min-h-11 flex-1 bg-primary-400 px-4 py-3',
      )}
      accessibilityRole="link"
      accessibilityLabel={accessibilityLabel}
      accessibilityHint={en.crisis.help.linkHint}
    >
      <Text
        className={cn(
          'text-center',
          compact ? 'font-body text-[12px] text-pearl' : 'font-body-semibold text-base text-white',
        )}
      >
        {label}
      </Text>
    </Pressable>
  );
}
