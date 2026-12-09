// ABOUTME: The lookbook's capsule: a hairline light green outline with no glow, turning the pressed green while held
// ABOUTME: and when it marks a chosen option. The one button shape every onboarding screen uses.

import * as Haptics from 'expo-haptics';
import type { ReactNode } from 'react';
import { Pressable, StyleSheet, View, type PressableProps, type StyleProp, type ViewStyle } from 'react-native';
import { cn } from '@/lib/utils';
import { Text } from '@/components/shared';

export interface CapsuleButtonProps extends Omit<PressableProps, 'style'> {
  label: string;
  /** A second, smaller line under the label. */
  detail?: string;
  /** Drawn just left of the label, the two centred together; the sign-in providers' logos. */
  icon?: ReactNode;
  /** In the pressed green, for an option the person has chosen. */
  selected?: boolean;
  /** A capsule by default; a card is a rounded rectangle filled with the supporting green, for options with a description. */
  shape?: 'capsule' | 'card';
  /** The label in the heading serif instead of the body face, where the lookbook draws an option's name that way;
   * 'bold' for the serif's bold face, as the conversation styles are drawn. */
  serifLabel?: boolean | 'bold';
  /** One of the onboarding ombre's greens to fill the option with, inside a faint light green outline that brightens
   * when the option is chosen. */
  shade?: string;
  className?: string;
  style?: StyleProp<ViewStyle>;
}

// The outline is a hairline, the thinnest line the screen can draw, as the lookbook asks of every capsule outline.
const HAIRLINE = { borderWidth: StyleSheet.hairlineWidth } as const;

export function CapsuleButton({
  label,
  detail,
  icon,
  selected = false,
  shape = 'capsule',
  serifLabel = false,
  shade,
  className,
  style,
  onPress,
  disabled,
  ...props
}: CapsuleButtonProps) {
  const isCard = shape === 'card';
  const isShaded = shade !== undefined;
  const handlePress: PressableProps['onPress'] = (event) => {
    Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
    onPress?.(event);
  };

  const labelText = (
    <Text
      className={cn(
        serifLabel ? cn(serifLabel === 'bold' ? 'font-serif-bold' : 'font-serif', 'text-[20px]') : isCard ? 'font-body text-[17px] font-semibold' : 'font-body text-[17px]',
        'text-pearl',
      )}
    >
      {label}
    </Text>
  );

  return (
    <Pressable
      onPress={handlePress}
      disabled={disabled}
      accessibilityRole="button"
      accessibilityLabel={detail ? `${label}. ${detail}` : label}
      accessibilityState={{ disabled: disabled ?? false, selected }}
      className={cn(
        'items-center justify-center px-6',
        isCard ? 'rounded-2xl py-5' : 'rounded-full py-3.5',
        isShaded
          ? cn('active:opacity-80', selected ? 'border-pearl' : 'border-sage/70')
          : isCard
            ? cn('bg-support active:bg-tonal', selected ? 'border-sage bg-tonal' : 'border-sage/30')
            : cn('border-sage active:bg-pressed', selected ? 'bg-pressed' : 'bg-transparent'),
        disabled && 'opacity-40',
        className,
      )}
      style={[HAIRLINE, isShaded ? { backgroundColor: shade } : null, style]}
      {...props}
    >
      {icon ? (
        <View className="flex-row items-center gap-3">
          {icon}
          {labelText}
        </View>
      ) : (
        labelText
      )}
      {detail ? (
        <Text className={cn('mt-1 text-center font-body', isCard ? 'text-[15px]' : 'text-[14px]', 'text-muted')}>
          {detail}
        </Text>
      ) : null}
    </Pressable>
  );
}
