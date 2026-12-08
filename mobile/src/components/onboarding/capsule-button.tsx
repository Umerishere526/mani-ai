// ABOUTME: The lookbook's capsule: a thin pearl outline with a faint glow, darkening to the pressed green while
// ABOUTME: held, or filled ivory when it marks a chosen option. The one button shape every onboarding screen uses.

import * as Haptics from 'expo-haptics';
import type { ReactNode } from 'react';
import { Pressable, StyleSheet, View, type PressableProps, type StyleProp, type ViewStyle } from 'react-native';
import { colors } from '@/lib/tokens';
import { cn } from '@/lib/utils';
import { Text } from '@/components/shared';

export interface CapsuleButtonProps extends Omit<PressableProps, 'style'> {
  label: string;
  /** A second, smaller line under the label. */
  detail?: string;
  /** Pinned at the capsule's left edge, with the label still centred; the sign-in providers' logos. */
  icon?: ReactNode;
  /** Filled ivory, for an option the person has chosen. */
  selected?: boolean;
  /** A capsule by default; a card is a rounded rectangle filled with the supporting green, for options with a description. */
  shape?: 'capsule' | 'card';
  /** The label in the heading serif instead of the body face, where the lookbook draws an option's name that way. */
  serifLabel?: boolean;
  className?: string;
  style?: StyleProp<ViewStyle>;
}

// The glow is a shadow, which has no className on native. The outline is a hairline, almost invisible, as the
// lookbook asks of every white outline (screen 12).
const GLOW = {
  borderWidth: StyleSheet.hairlineWidth,
  boxShadow: [{ offsetX: 0, offsetY: 0, blurRadius: 10, color: `${colors.pearl}2E` }],
} as const;

export function CapsuleButton({
  label,
  detail,
  icon,
  selected = false,
  shape = 'capsule',
  serifLabel = false,
  className,
  style,
  onPress,
  disabled,
  ...props
}: CapsuleButtonProps) {
  const isCard = shape === 'card';
  const handlePress: PressableProps['onPress'] = (event) => {
    Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
    onPress?.(event);
  };

  return (
    <Pressable
      onPress={handlePress}
      disabled={disabled}
      accessibilityRole="button"
      accessibilityLabel={detail ? `${label}. ${detail}` : label}
      accessibilityState={{ disabled: disabled ?? false, selected }}
      className={cn(
        'items-center justify-center border px-6',
        isCard ? 'rounded-2xl py-5' : 'rounded-full py-3.5',
        selected ? 'border-pearl bg-pearl' : isCard ? 'border-pearl/20 bg-support active:bg-tonal' : 'border-pearl/40 bg-transparent active:bg-pressed',
        disabled && 'opacity-40',
        className,
      )}
      style={[selected || isCard ? null : GLOW, style]}
      {...props}
    >
      {icon ? <View className="absolute left-5">{icon}</View> : null}
      <Text
        className={cn(
          serifLabel ? 'font-serif text-[20px]' : isCard ? 'font-body text-[17px] font-semibold' : 'font-body text-[15px]',
          selected ? 'text-primary-900' : 'text-pearl',
        )}
      >
        {label}
      </Text>
      {detail ? (
        <Text className={cn('mt-1 text-center font-body', isCard ? 'text-[15px]' : 'text-[12px]', selected ? 'text-primary-700' : 'text-sage')}>
          {detail}
        </Text>
      ) : null}
    </Pressable>
  );
}
