// ABOUTME: One exercise on a topic screen: a square capsule in its type's colour for the topic with the type's dot
// ABOUTME: formation, the title in the heading serif and the length in Avenir; opens the player when tapped.

import { router } from 'expo-router';
import { Pressable, View } from 'react-native';
import { Text } from '@/components/shared';
import { formationType } from '@/lib/dot-formations';
import { playerRoute } from '@/lib/library';
import { LIBRARY_TEXT, type TopicPalette } from '@/lib/library-palette';
import { exerciseAccessibilityLabel, exerciseMeta } from '@/lib/utils';
import en from '@/dictionaries/en.json';
import type { Exercise } from '@/types/exercise';
import { DotFormation } from './dot-formation';

export interface ExerciseCapsuleProps {
  exercise: Exercise;
  /** The topic's palette; the capsule and its dots take the exercise type's colours from it. */
  palette: TopicPalette;
  /** The capsule's side in points; the formation takes most of its width. */
  size: number;
  /** Its place among the exercises of its type on the topic screen. */
  variant: number;
}

export function ExerciseCapsule({ exercise, palette, size, variant }: ExerciseCapsuleProps) {
  const type = formationType(exercise.type);
  return (
    <Pressable
      onPress={() => router.push(playerRoute(exercise, variant))}
      disabled={!exercise.recorded}
      className="items-center justify-center rounded-[22px] px-2 active:opacity-85"
      style={{ width: size, height: size, backgroundColor: palette.capsules[type], opacity: exercise.recorded ? 1 : 0.6 }}
      accessibilityRole="button"
      accessibilityLabel={exerciseAccessibilityLabel(exercise)}
      accessibilityHint={exercise.recorded ? en.home.exerciseCardHint : undefined}
      accessibilityState={{ disabled: !exercise.recorded }}
    >
      <View importantForAccessibility="no-hide-descendants">
        <DotFormation type={type} size={size * 0.62} color={palette.dots[type]} completion={palette.completion[type]} variant={variant} />
      </View>
      <Text className="mt-1 text-center font-serif text-[14px] leading-[18px]" style={{ color: LIBRARY_TEXT.title }} numberOfLines={2}>
        {exercise.title}
      </Text>
      <Text className="mt-0.5 font-body text-[10px]" style={{ color: LIBRARY_TEXT.muted }}>{exerciseMeta(exercise).join(' · ')}</Text>
    </Pressable>
  );
}
