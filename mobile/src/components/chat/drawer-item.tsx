// ABOUTME: One line of the navigation drawer, in one of three tones: a main item (larger, ivory), a sub-item under its
// ABOUTME: parent (smaller, sage) or a quieter link; a soft highlight shows while pressed, with room for a leading icon
// ABOUTME: before the label and a trailing control after it.

import type { ReactNode } from 'react';
import { Pressable, View } from 'react-native';
import { cn } from '@/lib/utils';
import { Text } from '@/components/shared';

export type DrawerItemLevel = 'main' | 'sub' | 'link';

const LABEL: Record<DrawerItemLevel, string> = {
  main: 'font-body text-[18px] text-pearl',
  sub: 'font-body text-[14px] text-sage',
  link: 'font-body text-[14px] text-pearl/75',
};

const ROW_HEIGHT: Record<DrawerItemLevel, string> = {
  main: 'min-h-12',
  sub: 'min-h-10',
  link: 'min-h-11',
};

export interface DrawerItemProps {
  label: string;
  onPress?: () => void;
  level?: DrawerItemLevel;
  /** Drawn before the label, such as a social network's logo. */
  leading?: ReactNode;
  trailing?: ReactNode;
  accessibilityHint?: string;
  accessibilityState?: { expanded?: boolean };
}

export function DrawerItem({ label, onPress, level = 'main', leading, trailing, accessibilityHint, accessibilityState }: DrawerItemProps) {
  return (
    <View className="flex-row items-center">
      <Pressable
        onPress={onPress}
        accessibilityRole="button"
        accessibilityLabel={label}
        accessibilityHint={accessibilityHint}
        accessibilityState={accessibilityState}
        className={cn('flex-1 justify-center rounded-xl px-3 active:bg-pearl/10', ROW_HEIGHT[level])}
      >
        {leading ? (
          <View className="flex-row items-center gap-3">
            {leading}
            <Text className={LABEL[level]}>{label}</Text>
          </View>
        ) : (
          <Text className={LABEL[level]}>{label}</Text>
        )}
      </Pressable>
      {trailing}
    </View>
  );
}
