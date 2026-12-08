// ABOUTME: The pressable behind every onboarding choice: a hairline pearl outline with nothing inside, or one of the
// ABOUTME: lookbook's tonal greens with no outline, filled ivory once chosen. The circle and tile shapes set its size.

import * as Haptics from 'expo-haptics';
import { Pressable, type StyleProp, type ViewStyle } from 'react-native';
import { Text } from '@/components/shared';
import { cn } from '@/lib/utils';

export interface SelectionOptionProps {
  label: string;
  selected: boolean;
  onPress: () => void;
  /** A tonal green to fill the option with instead of the outline. */
  shade?: string;
  className?: string;
  style?: StyleProp<ViewStyle>;
}

// The lookbook asks for outlines "extremely thin and minimal".
const OUTLINE_WIDTH = 0.5;

function fillClass(selected: boolean, shaded: boolean): string {
  if (selected) return 'border-pearl bg-pearl';
  if (shaded) return 'border-transparent active:opacity-80';
  return 'border-pearl/70 bg-transparent active:bg-pearl/10';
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
      className={cn('items-center justify-center border px-3', fillClass(selected, shade !== undefined), className)}
      style={[{ borderWidth: OUTLINE_WIDTH }, shade !== undefined && !selected ? { backgroundColor: shade } : null, style]}
    >
      <Text className={cn('text-center font-body text-[13px] leading-[18px]', selected ? 'text-primary-900' : 'text-pearl')}>{label}</Text>
    </Pressable>
  );
}
