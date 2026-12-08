// ABOUTME: One exercise on a topic screen: a square capsule in one of the topic's shades with the exercise type's
// ABOUTME: dot formation, the title in the heading serif and the length in Avenir; opens the player when tapped.

import { router } from 'expo-router';
import { Pressable, View } from 'react-native';
import { Text } from '@/components/shared';
import { formationType } from '@/lib/dot-formations';
import { exerciseAccessibilityLabel, exerciseMeta } from '@/lib/utils';
import en from '@/dictionaries/en.json';
import type { Exercise } from '@/types/exercise';
import { DotFormation } from './dot-formation';

export interface ExerciseCapsuleProps {
  exercise: Exercise;
  /** The capsule's fill, one of the topic's shades. */
  color: string;
  /** The topic's colour as "r, g, b", for the dots. */
  rgb: string;
  /** The capsule's side in points; the formation takes a little over half of it. */
  size: number;
}

export function ExerciseCapsule({ exercise, color, rgb, size }: ExerciseCapsuleProps) {
  return (
    <Pressable
      onPress={() => router.push(`/exercises/player/${exercise.id}`)}
      disabled={!exercise.recorded}
      className="items-center justify-center rounded-[22px] px-2 active:opacity-85"
      style={{ width: size, height: size, backgroundColor: color, opacity: exercise.recorded ? 1 : 0.6 }}
      accessibilityRole="button"
      accessibilityLabel={exerciseAccessibilityLabel(exercise)}
      accessibilityHint={exercise.recorded ? en.home.exerciseCardHint : undefined}
      accessibilityState={{ disabled: !exercise.recorded }}
    >
      <View importantForAccessibility="no-hide-descendants">
        <DotFormation type={formationType(exercise.type)} size={size * 0.55} rgb={rgb} />
      </View>
      <Text className="mt-1 text-center font-serif text-[14px] leading-[18px] text-pearl" numberOfLines={2}>
        {exercise.title}
      </Text>
      <Text className="mt-0.5 font-body text-[10px] text-mist">{exerciseMeta(exercise).join(' · ')}</Text>
    </Pressable>
  );
}
