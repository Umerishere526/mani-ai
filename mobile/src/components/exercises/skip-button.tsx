// ABOUTME: The player's 15-second rewind or forward button: a circling arrow with the seconds at its centre,
// ABOUTME: turning back or ahead.

import { Pressable, View } from 'react-native';
import { Feather } from '@react-native-vector-icons/feather';
import { Text } from '@/components/shared';
import { colors } from '@/lib/tokens';
import en from '@/dictionaries/en.json';

export interface SkipButtonProps {
  direction: 'back' | 'forward';
  onPress: () => void;
}

export function SkipButton({ direction, onPress }: SkipButtonProps) {
  const back = direction === 'back';
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityLabel={back ? en.exercises.rewindLabel : en.exercises.forwardLabel}
      hitSlop={8}
      className="size-11 items-center justify-center active:opacity-70"
    >
      <Feather name={back ? 'rotate-ccw' : 'rotate-cw'} size={30} color={colors.pearl} />
      <View className="absolute inset-0 items-center justify-center" pointerEvents="none">
        <Text className="font-body text-[9px] text-pearl" importantForAccessibility="no">{en.exercises.skipSeconds}</Text>
      </View>
    </Pressable>
  );
}
