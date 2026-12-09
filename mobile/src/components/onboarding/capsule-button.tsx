// ABOUTME: The lookbook's capsule: a hairline light green outline with a slowly breathing glow, turning the pressed green
// ABOUTME: while held and when it marks a chosen option. The one button shape every onboarding screen uses.

import * as Haptics from 'expo-haptics';
import type { ReactNode } from 'react';
import { Pressable, StyleSheet, View, type PressableProps, type StyleProp, type ViewStyle } from 'react-native';
import { cn } from '@/lib/utils';
import { Text } from '@/components/shared';
import { CapsuleGlow } from './capsule-glow';

export interface CapsuleButtonProps extends Omit<PressableProps, 'style'> {
  label: string;
  /** A second, smaller line under the label. */
  detail?: string;
  /** Pinned at the capsule's left edge, with the label still centred; the sign-in providers' logos. */
  icon?: ReactNode;
  /** In the pressed green, for an option the person has chosen. */
  selected?: boolean;
  /** A capsule by default; a card is a rounded rectangle filled with the supporting green, for options with a description. */
  shape?: 'capsule' | 'card';
  /** The label in the heading serif instead of the body face, where the lookbook draws an option's name that way. */
  serifLabel?: boolean;
  /** One of the onboarding ombre's greens to fill the option with; chosen, it gains the light green outline. */
  shade?: string;
  /** A brand green outline and muted green label, for a light background where the light outline would disappear. */
  onLight?: boolean;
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
  onLight = false,
  className,
  style,
  onPress,
  disabled,
  ...props
}: CapsuleButtonProps) {
  const isCard = shape === 'card';
  const isShaded = shade !== undefined;
  const glows = !selected && !isCard && !isShaded && !onLight;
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
        'items-center justify-center px-6',
        isCard ? 'rounded-2xl py-5' : 'rounded-full py-3.5',
        onLight
          ? 'border-primary-900 bg-transparent active:bg-primary-900/10'
          : isShaded
            ? cn('active:opacity-80', selected ? 'border-sage' : 'border-transparent')
            : isCard
              ? cn('bg-support active:bg-tonal', selected ? 'border-sage bg-tonal' : 'border-sage/30')
              : cn('border-sage active:bg-pressed', selected ? 'bg-pressed' : 'bg-transparent'),
        disabled && 'opacity-40',
        className,
      )}
      style={[HAIRLINE, isShaded ? { backgroundColor: shade } : null, style]}
      {...props}
    >
      {glows ? <CapsuleGlow /> : null}
      {icon ? <View className="absolute left-5">{icon}</View> : null}
      <Text
        className={cn(
          serifLabel ? 'font-serif text-[20px]' : isCard ? 'font-body text-[17px] font-semibold' : 'font-body text-[15px]',
          onLight ? 'text-primary-900/75' : 'text-pearl',
        )}
      >
        {label}
      </Text>
      {detail ? (
        <Text className={cn('mt-1 text-center font-body', isCard ? 'text-[15px]' : 'text-[12px]', 'text-muted')}>
          {detail}
        </Text>
      ) : null}
    </Pressable>
  );
}
