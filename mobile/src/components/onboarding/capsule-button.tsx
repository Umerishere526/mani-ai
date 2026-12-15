// ABOUTME: The lookbook's capsule: a thin outline in the tonal family's lightest green, turning the pressed green while held
// ABOUTME: and when it marks a chosen option. The one button shape every onboarding screen uses.

import * as Haptics from 'expo-haptics';
import type { ReactNode } from 'react';
import { Pressable, View, type PressableProps, type StyleProp, type ViewStyle } from 'react-native';
import { cn } from '@/lib/utils';
import { ManiLogo, Text } from '@/components/shared';

export interface CapsuleButtonProps extends Omit<PressableProps, 'style'> {
  label: string;
  /** A second, smaller line under the label. */
  detail?: string;
  /** Classes for the detail, for a card whose detail the lookbook draws smaller or in another colour. */
  detailClassName?: string;
  /** The fewest lines the detail takes, so options whose details wrap differently stay the same height. */
  detailLines?: number;
  /** Holds one line for the detail before it is known and keeps it to that line, so a card whose detail loads
   * afterwards does not grow when it arrives. */
  reserveDetailLine?: boolean;
  /** Drawn at the capsule's left, in the same place on every capsule so a stack of them lines its icons up in one
   * column, centred on the label's line; the label stays centred in the capsule. */
  icon?: ReactNode;
  /** The mani logo after the label, naming mani in the label as Manasa's Roca Two logo rather than the word. */
  logoAfterLabel?: boolean;
  /** In the pressed green, for an option the person has chosen. */
  selected?: boolean;
  /** A capsule by default; a card is a rounded rectangle filled with the supporting green, for options with a description. */
  shape?: 'capsule' | 'card';
  /** The label in the heading serif instead of the body face, where the lookbook draws an option's name that way;
   * 'bold' for the serif's bold face, as the conversation styles are drawn. */
  serifLabel?: boolean | 'bold';
  /** Classes for the label, for a capsule whose label the lookbook draws at another size. */
  labelClassName?: string;
  /** One of the onboarding ombre's greens to fill the option with, inside the faint outline; a chosen option's outline
   * turns a thicker, brighter green (never white), as Manasa asked on the review call. */
  shade?: string;
  className?: string;
  style?: StyleProp<ViewStyle>;
}

// An empty line still takes a line's height, which a reserved detail needs before its text arrives.
const NO_BREAK_SPACE = '\u00A0';
// The detail's line height and the gap above it, per shape: a reserved but empty detail line moves the label down by
// half of their sum, so the label sits in the middle of the card until its detail arrives.
const DETAIL_LINE = { card: 20, capsule: 18 } as const;
const DETAIL_GAP = 4;
// The logo after a label, a little shorter than the label's text so it reads as a mark beside the word (Manasa, 2026-12-15).
const LABEL_LOGO = 14;

export function CapsuleButton({
  label,
  detail,
  detailClassName,
  detailLines,
  reserveDetailLine = false,
  icon,
  logoAfterLabel = false,
  selected = false,
  shape = 'capsule',
  serifLabel = false,
  labelClassName,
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

  const detailLine = DETAIL_LINE[shape];
  const isDetailWaiting = reserveDetailLine && !detail;
  // A label beside an icon stays on its one line, shrinking a little if a large system text size would wrap it.
  const labelWords = (
    <Text
      numberOfLines={icon ? 1 : undefined}
      adjustsFontSizeToFit={icon !== undefined}
      style={isDetailWaiting ? { transform: [{ translateY: (detailLine + DETAIL_GAP) / 2 }] } : undefined}
      className={cn(
        serifLabel ? cn(serifLabel === 'bold' ? 'font-serif-bold' : 'font-serif', 'text-[20px]') : isCard ? 'font-body text-[17px] font-semibold' : 'font-body text-[17px]',
        'text-pearl',
        icon && 'shrink',
        labelClassName,
      )}
    >
      {label}
    </Text>
  );
  const labelText = logoAfterLabel ? (
    <View className="flex-row items-baseline gap-x-1.5">
      {labelWords}
      <ManiLogo height={LABEL_LOGO} />
    </View>
  ) : (
    labelWords
  );

  const detailText =
    detail || reserveDetailLine ? (
      <Text
        numberOfLines={reserveDetailLine ? 1 : undefined}
        className={cn('mt-1 text-center font-body', isCard ? 'text-[15px]' : 'text-[14px]', 'text-muted', detailClassName)}
        style={{ lineHeight: detailLine, minHeight: detailLine * (detailLines ?? 1) }}
      >
        {detail ?? NO_BREAK_SPACE}
      </Text>
    ) : null;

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
        isShaded
          ? cn('active:opacity-80', selected ? 'border-2 border-primary-300' : 'border-outline')
          : isCard
            ? cn('bg-support active:bg-tonal', selected ? 'border-sage bg-tonal' : 'border-outline')
            : cn('border-outline active:bg-pressed', selected ? 'bg-pressed' : 'bg-transparent'),
        disabled && 'opacity-40',
        className,
      )}
      style={[isShaded ? { backgroundColor: shade } : null, style]}
      {...props}
    >
      {icon ? (
        <View className="w-full flex-row items-center justify-center">
          <View className="absolute left-0 h-6 w-6 items-center justify-center">{icon}</View>
          <View className="shrink px-8">{labelText}</View>
        </View>
      ) : (
        labelText
      )}
      {detailText}
    </Pressable>
  );
}
