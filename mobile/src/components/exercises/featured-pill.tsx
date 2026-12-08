// ABOUTME: The pill at the foot of a library card naming the topic's featured exercise and its length; tapping it
// ABOUTME: opens that exercise straight in the player.

import { router } from 'expo-router';
import { Pressable } from 'react-native';
import { Text } from '@/components/shared';
import { withLength } from '@/lib/utils';
import type { Exercise } from '@/types/exercise';

export interface FeaturedPillProps {
  exercise: Exercise;
}

export function FeaturedPill({ exercise }: FeaturedPillProps) {
  const label = withLength(exercise.title, exercise.durationMinutes);
  return (
    <Pressable
      onPress={() => router.push(`/exercises/player/${exercise.id}`)}
      accessibilityRole="button"
      accessibilityLabel={label}
      className="mt-2.5 bg-pearl/10 px-[9px] py-1.5 active:opacity-80"
      style={{ borderRadius: 12 }}
    >
      <Text className="text-xs leading-4 text-pearl">{label}</Text>
    </Pressable>
  );
}
