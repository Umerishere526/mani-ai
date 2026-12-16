// ABOUTME: Recently Used or Favorites on the Library route: the heading at the Library's size, then the person's
// ABOUTME: exercises in their order as the topic screens' capsules, two to a row, or a line saying the list is still empty.

import { useWindowDimensions, View } from 'react-native';
import { Text } from '@/components/shared';
import { ownTopicVariants } from '@/lib/library';
import { inOrder } from '@/lib/library-lists';
import { topicPalette } from '@/lib/library-palette';
import type { Exercise } from '@/types/exercise';
import { CAPSULE_GAP, ExerciseCapsulePairs } from './exercise-capsule-pairs';

/** The Library route's side padding (its `px-5`). */
const SCREEN_PADDING = 20;
const paletteOf = (exercise: Exercise) => topicPalette(exercise.category);

export interface LibraryListProps {
  title: string;
  ids: string[];
  catalog: Exercise[];
  emptyText: string;
}

export function LibraryList({ title, ids, catalog, emptyText }: LibraryListProps) {
  const { width } = useWindowDimensions();
  const exercises = inOrder(ids, catalog);
  const variants = ownTopicVariants(catalog);
  const capsuleSize = (width - SCREEN_PADDING * 2 - CAPSULE_GAP) / 2;
  return (
    <View>
      <Text className="mb-6 mt-2 font-serif text-[30px] leading-[38px] text-pearl" accessibilityRole="header">
        {title}
      </Text>
      {exercises.length === 0 ? (
        <Text className="mt-6 text-center font-body text-[14px] text-sage">{emptyText}</Text>
      ) : (
        <ExerciseCapsulePairs exercises={exercises} size={capsuleSize} paletteFor={paletteOf} variants={variants} />
      )}
    </View>
  );
}
