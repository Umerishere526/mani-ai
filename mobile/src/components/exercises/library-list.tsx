// ABOUTME: Recently Used or Favorites on the Library route: the heading at the Library's size, then the person's
// ABOUTME: exercises in the list's order as the topic screens' capsules, two to a row, or a line saying the list is still empty.

import { useWindowDimensions, View } from 'react-native';
import { Text } from '@/components/shared';
import { ownTopicVariants } from '@/lib/library';
import { shownList, type PersonalList } from '@/lib/library-lists';
import { topicPalette } from '@/lib/library-palette';
import type { Exercise } from '@/types/exercise';
import en from '@/dictionaries/en.json';
import { CAPSULE_GAP, ExerciseCapsulePairs } from './exercise-capsule-pairs';

/** The Library route's side padding (its `px-5`). */
const SCREEN_PADDING = 20;
const paletteOf = (exercise: Exercise) => topicPalette(exercise.category);
const TEXT = {
  recent: { title: en.exercises.recentlyUsed, empty: en.exercises.recentEmpty },
  favorites: { title: en.exercises.favorites, empty: en.exercises.favoritesEmpty },
} as const;

export interface LibraryListProps {
  list: PersonalList;
  ids: string[];
  catalog: Exercise[];
}

export function LibraryList({ list, ids, catalog }: LibraryListProps) {
  const { width } = useWindowDimensions();
  const { title, empty } = TEXT[list];
  const exercises = shownList(list, ids, catalog);
  const variants = ownTopicVariants(catalog);
  const capsuleSize = (width - SCREEN_PADDING * 2 - CAPSULE_GAP) / 2;
  return (
    <View>
      <Text className="mb-6 mt-2 font-serif text-[30px] leading-[38px] text-pearl" accessibilityRole="header">
        {title}
      </Text>
      {exercises.length === 0 ? (
        <Text className="mt-6 text-center font-body text-[14px] text-sage">{empty}</Text>
      ) : (
        <ExerciseCapsulePairs exercises={exercises} size={capsuleSize} paletteFor={paletteOf} variants={variants} />
      )}
    </View>
  );
}
