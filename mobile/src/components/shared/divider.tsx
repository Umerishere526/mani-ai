// ABOUTME: A faint horizontal hairline in a low-opacity ivory, for setting sections of a screen apart without weight;
// ABOUTME: the caller adds its own spacing and inset.

import { StyleSheet, View } from 'react-native';
import { cn } from '@/lib/utils';

const HAIRLINE = { height: StyleSheet.hairlineWidth } as const;

export interface DividerProps {
  className?: string;
}

export function Divider({ className }: DividerProps) {
  return <View className={cn('bg-pearl/20', className)} style={HAIRLINE} />;
}
