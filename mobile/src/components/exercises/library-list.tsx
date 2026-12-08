// ABOUTME: Recently Used or Favorites on the Library route: the heading, then the person's exercises in their
// ABOUTME: order as rows, or a line saying the list is still empty.

import { View } from 'react-native';
import { Text } from '@/components/shared';
import { inOrder } from '@/lib/library-lists';
import type { Exercise } from '@/types/exercise';
import { ExerciseRow } from './exercise-row';

export interface LibraryListProps {
  title: string;
  ids: string[];
  catalog: Exercise[];
  emptyText: string;
}

export function LibraryList({ title, ids, catalog, emptyText }: LibraryListProps) {
  const exercises = inOrder(ids, catalog);
  return (
    <View>
      <Text className="mb-2 font-serif text-[20px] leading-[28px] text-pearl" accessibilityRole="header">
        {title}
      </Text>
      {exercises.length === 0 ? (
        <Text className="mt-6 text-center font-body text-[14px] text-sage">{emptyText}</Text>
      ) : (
        exercises.map((exercise) => <ExerciseRow key={exercise.id} exercise={exercise} />)
      )}
    </View>
  );
}
