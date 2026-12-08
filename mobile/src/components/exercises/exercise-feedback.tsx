// ABOUTME: Thumbs up or down, shown over the foot of the spirit once a recording ends; the chosen thumb fills
// ABOUTME: pearl and both lock, as the person has answered.

import { Pressable } from 'react-native';
import Animated, { FadeInDown } from 'react-native-reanimated';
import { Feather } from '@react-native-vector-icons/feather';
import { colors } from '@/lib/tokens';
import { cn } from '@/lib/utils';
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
    <Animated.View entering={FadeInDown.duration(500)} className="absolute inset-x-0 bottom-2 flex-row justify-center gap-3.5">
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
            className={cn(
              'size-14 items-center justify-center rounded-full border border-pearl/30 active:scale-95',
              chosen ? 'bg-pearl' : 'bg-pearl/10',
            )}
          >
            <Feather name={thumb.icon} size={24} color={chosen ? colors.primary[900] : colors.pearl} />
          </Pressable>
        );
      })}
    </Animated.View>
  );
}
