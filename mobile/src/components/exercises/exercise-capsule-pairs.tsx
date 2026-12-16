// ABOUTME: Exercises as Library capsules two to a row, as a topic screen, My Favorites and Recently Used show them,
// ABOUTME: each in the colours and dot pattern its caller gives it.

import { View } from 'react-native';
import { pairs } from '@/lib/library';
import type { TopicPalette } from '@/lib/library-palette';
import type { Exercise } from '@/types/exercise';
import { ExerciseCapsule } from './exercise-capsule';

/** The gap between capsules, across and down. */
export const CAPSULE_GAP = 12;

export interface ExerciseCapsulePairsProps {
  exercises: Exercise[];
  size: number;
  paletteFor: (exercise: Exercise) => TopicPalette;
  variants: Map<string, number>;
}

export function ExerciseCapsulePairs({ exercises, size, paletteFor, variants }: ExerciseCapsulePairsProps) {
  return (
    <View style={{ gap: CAPSULE_GAP }}>
      {pairs(exercises).map((row) => (
        <View key={row[0]?.id ?? ''} className="flex-row" style={{ gap: CAPSULE_GAP }}>
          {row.map((exercise) => (
            <ExerciseCapsule key={exercise.id} exercise={exercise} palette={paletteFor(exercise)} size={size} variant={variants.get(exercise.id) ?? 0} />
          ))}
        </View>
      ))}
    </View>
  );
}
