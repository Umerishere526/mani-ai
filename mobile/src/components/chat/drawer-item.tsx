// ABOUTME: One line of the navigation drawer: an Avenir label in ivory (sage when indented as a sub-item), with room
// ABOUTME: for a trailing chevron. A row without a destination renders the same and does nothing when pressed.

import type { ReactNode } from 'react';
import { Pressable } from 'react-native';
import { cn } from '@/lib/utils';
import { Text } from '@/components/shared';

export interface DrawerItemProps {
  label: string;
  onPress?: () => void;
  /** A sub-item, set in from its parent. */
  indent?: boolean;
  trailing?: ReactNode;
  accessibilityHint?: string;
  accessibilityState?: { expanded?: boolean };
}

export function DrawerItem({ label, onPress, indent = false, trailing, accessibilityHint, accessibilityState }: DrawerItemProps) {
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityLabel={label}
      accessibilityHint={accessibilityHint}
      accessibilityState={accessibilityState}
      className={cn('min-h-11 flex-row items-center justify-between py-2 active:opacity-60', indent && 'pl-5')}
    >
      <Text className={cn('font-body text-[15px]', indent ? 'text-sage' : 'text-pearl')}>{label}</Text>
      {trailing}
    </Pressable>
  );
}
