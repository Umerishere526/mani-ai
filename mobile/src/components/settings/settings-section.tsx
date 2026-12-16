// ABOUTME: Groups a set of SettingsRow items under a small uppercase section label, in the drawer's
// ABOUTME: section-label style, with consistent spacing between sections.

import type { ReactNode } from 'react';
import { View } from 'react-native';
import { Text } from '@/components/shared';

export interface SettingsSectionProps {
  title: string;
  children: ReactNode;
}

export function SettingsSection({ title, children }: SettingsSectionProps) {
  return (
    <View className="mt-8">
      <Text className="mb-1 font-body text-[11px] uppercase tracking-[2px] text-stone">{title}</Text>
      <View>{children}</View>
    </View>
  );
}
