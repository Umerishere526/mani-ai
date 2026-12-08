// ABOUTME: The pressable behind every onboarding choice: a translucent green with a hairline outline, or one of the
// ABOUTME: lookbook's tonal greens with no outline, filled ivory once chosen. The circle and tile shapes set its size.

import * as Haptics from 'expo-haptics';
import { Pressable, type StyleProp, type ViewStyle } from 'react-native';
import { Text } from '@/components/shared';
import type { LadderShade } from '@/lib/onboarding/grid';
import { cn } from '@/lib/utils';

export interface SelectionOptionProps {
  label: string;
  selected: boolean;
  onPress: () => void;
  /** A tonal green to fill the option with instead of the outlined translucent green. */
  shade?: LadderShade;
  className?: string;
  style?: StyleProp<ViewStyle>;
}

const SHADE_CLASS: Record<LadderShade, string> = {
  support: 'bg-support',
  tonal: 'bg-tonal',
  moss: 'bg-moss',
};

function fillClass(selected: boolean, shade: LadderShade | undefined): string {
  if (selected) return 'border-pearl bg-pearl';
  if (shade) return cn('border-transparent active:opacity-80', SHADE_CLASS[shade]);
  return 'border-pearl/25 bg-pearl/10 active:bg-pearl/20';
}

export function SelectionOption({ label, selected, onPress, shade, className, style }: SelectionOptionProps) {
  const handlePress = () => {
    Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
    onPress();
  };

  return (
    <Pressable
      onPress={handlePress}
      accessibilityRole="button"
      accessibilityLabel={label}
      accessibilityState={{ selected }}
      className={cn('items-center justify-center border px-3', fillClass(selected, shade), className)}
      style={[{ borderWidth: 0.5 }, style]}
    >
      <Text className={cn('text-center font-body text-[13px] leading-[18px]', selected ? 'text-primary-900' : 'text-pearl')}>{label}</Text>
    </Pressable>
  );
}
