// ABOUTME: One line of the navigation drawer, in one of three tones: a main item (larger, ivory), a sub-item under its
// ABOUTME: parent (smaller, sage) or a quieter link; a soft highlight shows while pressed, with room for a trailing control.

import type { ReactNode } from 'react';
import { Pressable, View } from 'react-native';
import { cn } from '@/lib/utils';
import { Text } from '@/components/shared';

export type DrawerItemLevel = 'main' | 'sub' | 'link';

const LABEL: Record<DrawerItemLevel, string> = {
  main: 'font-body-medium text-[16px] text-pearl',
  sub: 'font-body text-[14px] text-sage',
  link: 'font-body text-[14px] text-pearl/75',
};

export interface DrawerItemProps {
  label: string;
  onPress?: () => void;
  level?: DrawerItemLevel;
  trailing?: ReactNode;
  accessibilityHint?: string;
  accessibilityState?: { expanded?: boolean };
}

export function DrawerItem({ label, onPress, level = 'main', trailing, accessibilityHint, accessibilityState }: DrawerItemProps) {
  return (
    <View className="flex-row items-center">
      <Pressable
        onPress={onPress}
        accessibilityRole="button"
        accessibilityLabel={label}
        accessibilityHint={accessibilityHint}
        accessibilityState={accessibilityState}
        className={cn('flex-1 justify-center rounded-xl px-3 active:bg-pearl/10', level === 'sub' ? 'min-h-10' : 'min-h-11')}
      >
        <Text className={LABEL[level]}>{label}</Text>
      </Pressable>
      {trailing}
    </View>
  );
}
