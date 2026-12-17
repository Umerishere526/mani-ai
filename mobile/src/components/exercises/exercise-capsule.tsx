// ABOUTME: One exercise on a topic screen: a capsule in its type's shade of the topic's colour, naming the type at the
// ABOUTME: top over its dot formation, then the title in the heading serif and the length in Avenir; opens the player.

import { router } from 'expo-router';
import { Pressable, View } from 'react-native';
import { Text } from '@/components/shared';
import { formationType } from '@/lib/dot-formations';
import { playerRoute } from '@/lib/library';
import { LIBRARY_TEXT, type TopicPalette } from '@/lib/library-palette';
import { exerciseAccessibilityLabel, exerciseLength } from '@/lib/utils';
import en from '@/dictionaries/en.json';
import type { Exercise } from '@/types/exercise';
import { DotFormation } from './dot-formation';

/** The capsule's height against its width: taller than a square, so the type, the title's two lines and the length
 * each have room under the formation. */
const HEIGHT_OF_WIDTH = 1.22;
const FORMATION_OF_WIDTH = 0.5;
/** The capsule's corner radius: where its left edge turns straight, which the topic heading lines up with. */
export const CAPSULE_RADIUS = 22;

export interface ExerciseCapsuleProps {
  exercise: Exercise;
  /** The topic's palette; the capsule and its dots take the exercise type's colours from it. */
  palette: TopicPalette;
  /** The capsule's width in points. */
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
      className="items-center justify-between px-4 py-4 active:opacity-85"
      style={{ width: size, height: size * HEIGHT_OF_WIDTH, borderRadius: CAPSULE_RADIUS, backgroundColor: palette.capsules[type], opacity: exercise.recorded ? 1 : 0.6 }}
      accessibilityRole="button"
      accessibilityLabel={exerciseAccessibilityLabel(exercise)}
      accessibilityHint={exercise.recorded ? en.home.exerciseCardHint : undefined}
      accessibilityState={{ disabled: !exercise.recorded }}
    >
      <Text className="font-body text-[13px] uppercase tracking-[1.5px]" style={{ color: LIBRARY_TEXT.muted }} numberOfLines={1}>
        {exercise.type}
      </Text>
      <View importantForAccessibility="no-hide-descendants">
        <DotFormation type={type} size={size * FORMATION_OF_WIDTH} color={palette.dots[type]} gradient={palette.gradients[type]} variant={variant} />
      </View>
      <View className="items-center">
        <Text className="text-center font-serif text-[15px] leading-[21px]" style={{ color: LIBRARY_TEXT.title }} numberOfLines={2}>
          {exercise.title}
        </Text>
        <Text className="mt-1.5 font-body text-[13px]" style={{ color: LIBRARY_TEXT.muted }}>
          {exercise.recorded ? exerciseLength(exercise) : en.exercises.comingSoonItem}
        </Text>
      </View>
    </Pressable>
  );
}
