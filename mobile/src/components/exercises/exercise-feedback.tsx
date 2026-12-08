// ABOUTME: Thumbs up or down, taking the controls' place once a recording ends: outlined thumbs in the Library's light
// ABOUTME: text colour, the chosen one filled, and both lock once the person has answered.

import { Pressable } from 'react-native';
import Animated, { FadeInDown } from 'react-native-reanimated';
import { Ionicons } from '@react-native-vector-icons/ionicons';
import { LIBRARY_TEXT } from '@/lib/library-palette';
import type { ExerciseRating } from '@/types/exercise';
import en from '@/dictionaries/en.json';

const THUMBS: { rating: ExerciseRating; icon: 'thumbs-up' | 'thumbs-down'; label: string }[] = [
  { rating: 'up', icon: 'thumbs-up', label: en.exercises.helpedLabel },
  { rating: 'down', icon: 'thumbs-down', label: en.exercises.notHelpedLabel },
];

export interface ExerciseFeedbackProps {
  rating: ExerciseRating | null;
  onRate: (rating: ExerciseRating) => void;
}

export function ExerciseFeedback({ rating, onRate }: ExerciseFeedbackProps) {
  return (
    <Animated.View entering={FadeInDown.duration(500)} className="flex-row justify-center gap-8">
      {THUMBS.map((thumb) => {
        const chosen = rating === thumb.rating;
        return (
          <Pressable
            key={thumb.rating}
            onPress={() => onRate(thumb.rating)}
            disabled={rating !== null}
            accessibilityRole="button"
            accessibilityLabel={thumb.label}
            accessibilityState={{ selected: chosen, disabled: rating !== null }}
            hitSlop={8}
            className="size-11 items-center justify-center active:opacity-70"
          >
            <Ionicons name={chosen ? thumb.icon : `${thumb.icon}-outline`} size={26} color={LIBRARY_TEXT.title} />
          </Pressable>
        );
      })}
    </Animated.View>
  );
}
