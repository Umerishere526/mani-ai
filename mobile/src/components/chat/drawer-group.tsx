// ABOUTME: A drawer item with sub-items folded beneath it: a chevron opens and closes them, and they sit behind a thin
// ABOUTME: guide line so they read as the parent's. The parent's own label goes somewhere when given a destination.

import { useState, type ReactNode } from 'react';
import { Pressable, StyleSheet, View } from 'react-native';
import { Ionicons } from '@react-native-vector-icons/ionicons';
import en from '@/dictionaries/en.json';
import { colors } from '@/lib/tokens';
import { DrawerItem } from './drawer-item';

export interface DrawerGroupProps {
  label: string;
  /** Where the parent's label leads; without one, pressing it opens and closes the group. */
  onPress?: () => void;
  accessibilityHint?: string;
  children: ReactNode;
}

const GUIDE = { borderLeftWidth: StyleSheet.hairlineWidth } as const;

export function DrawerGroup({ label, onPress, accessibilityHint, children }: DrawerGroupProps) {
  const [open, setOpen] = useState(false);
  const toggle = () => setOpen((value) => !value);

  return (
    <View>
      <DrawerItem
        label={label}
        onPress={onPress ?? toggle}
        accessibilityHint={accessibilityHint}
        accessibilityState={onPress ? undefined : { expanded: open }}
        trailing={
          <Pressable
            onPress={toggle}
            hitSlop={8}
            className="h-11 w-11 items-center justify-center rounded-xl active:bg-pearl/10"
            accessibilityRole="button"
            accessibilityLabel={`${label}, ${open ? en.drawer.collapse : en.drawer.expand}`}
            accessibilityState={{ expanded: open }}
          >
            <Ionicons name={open ? 'chevron-up' : 'chevron-down'} size={16} color={colors.stone} />
          </Pressable>
        }
      />
      {open ? (
        <View className="mb-1 ml-4 border-sage/30 pl-1" style={GUIDE}>
          {children}
        </View>
      ) : null}
    </View>
  );
}
