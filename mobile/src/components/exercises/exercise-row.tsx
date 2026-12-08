// ABOUTME: One exercise in a Library list (search results, Recently Used, Favorites): its title in the heading serif
// ABOUTME: over its length and type (or Coming soon), opening the player when tapped; one not yet recorded opens nothing.

import { router } from 'expo-router';
import { Pressable, View } from 'react-native';
import { Feather } from '@react-native-vector-icons/feather';
import { Text } from '@/components/shared';
import { playerRoute } from '@/lib/library';
import { colors } from '@/lib/tokens';
import { exerciseAccessibilityLabel, exerciseMeta } from '@/lib/utils';
import en from '@/dictionaries/en.json';
import type { Exercise } from '@/types/exercise';

export interface ExerciseRowProps {
  exercise: Exercise;
}

export function ExerciseRow({ exercise }: ExerciseRowProps) {
  return (
    <View>
      <Pressable
        onPress={() => router.push(playerRoute(exercise))}
        disabled={!exercise.recorded}
        className="flex-row items-center py-3.5 active:opacity-70"
        accessibilityRole="button"
        accessibilityLabel={exerciseAccessibilityLabel(exercise)}
        accessibilityHint={exercise.recorded ? en.home.exerciseCardHint : undefined}
        accessibilityState={{ disabled: !exercise.recorded }}
      >
        <View className="flex-1">
          <Text className={exercise.recorded ? 'font-serif text-[16px] leading-[22px] text-pearl' : 'font-serif text-[16px] leading-[22px] text-pearl/60'}>
            {exercise.title}
          </Text>
          <Text className="mt-0.5 font-body text-[12px] text-sage">{exerciseMeta(exercise).join(' · ')}</Text>
        </View>
        {exercise.recorded ? <Feather name="chevron-right" size={18} color={colors.sage} /> : null}
      </Pressable>
      <View className="h-px bg-pearl/10" />
    </View>
  );
}
