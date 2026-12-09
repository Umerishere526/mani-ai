// ABOUTME: The pressable behind every onboarding choice: the Continue capsule's light green hairline with nothing inside,
// ABOUTME: or one of the lookbook's tonal greens; chosen, it fills the accent green or gains the outline. Shapes set its size.

import * as Haptics from 'expo-haptics';
import { Pressable, StyleSheet, type StyleProp, type ViewStyle } from 'react-native';
import { Text } from '@/components/shared';
import { cn } from '@/lib/utils';

export interface SelectionOptionProps {
  label: string;
  selected: boolean;
  onPress: () => void;
  /** A tonal green to fill the option with instead of the outline. */
  shade?: string;
  /** Where the label sits; centred unless the option is a long row read from the left. */
  align?: 'center' | 'start';
  /** The label's size and line height, where a shape sets its label larger than the circles' 13 points. */
  labelClassName?: string;
  className?: string;
  style?: StyleProp<ViewStyle>;
}

// The lookbook asks for outlines "extremely thin and minimal": a hairline, softened further on the outlined circles.
const OUTLINE = { borderWidth: StyleSheet.hairlineWidth } as const;

/** A shaded option keeps its tonal green when chosen and gains the outline; an outlined one fills the accent green.
 * The pressed style stays in both states: adding or removing it after the first render makes NativeWind remount the
 * option, which can swallow the tap. */
function fillClass(selected: boolean, shaded: boolean): string {
  if (shaded) return cn('active:opacity-80', selected ? 'border-sage' : 'border-transparent');
  return cn('border-sage/60', selected ? 'bg-moss active:bg-moss' : 'bg-transparent active:bg-pressed');
}

export function SelectionOption({ label, selected, onPress, shade, align = 'center', labelClassName, className, style }: SelectionOptionProps) {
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
      className={cn('justify-center px-3', align === 'center' ? 'items-center' : 'items-start', fillClass(selected, shade !== undefined), className)}
      style={[OUTLINE, shade !== undefined ? { backgroundColor: shade } : null, style]}
    >
      <Text className={cn('font-body text-[13px] leading-[18px] text-pearl', align === 'center' && 'text-center', labelClassName)}>{label}</Text>
    </Pressable>
  );
}
