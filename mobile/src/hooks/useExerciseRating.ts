// ABOUTME: The person's thumbs up or down on one exercise: shown at once, saved to the backend, and cleared again
// ABOUTME: if saving fails so they can answer once more.

import { useState } from 'react';
import { rateExercise } from '@/lib/api/exercises';
import type { ExerciseRating } from '@/types/exercise';

export function useExerciseRating(exerciseId: string) {
  const [rating, setRating] = useState<ExerciseRating | null>(null);

  const rate = (next: ExerciseRating) => {
    setRating(next);
    rateExercise(exerciseId, next).catch(() => setRating(null));
  };

  return { rating, rate };
}
