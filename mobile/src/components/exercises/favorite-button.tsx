// ABOUTME: The heart beside an exercise's title on the player that saves it to, or removes it from, the person's
// ABOUTME: Favorites on the device; an outline in the topic's colour, filled with it while it is saved.

import { Pressable } from 'react-native';
import { Ionicons } from '@react-native-vector-icons/ionicons';
import { useFavorites } from '@/hooks/useFavorites';
import en from '@/dictionaries/en.json';

export interface FavoriteButtonProps {
  exerciseId: string;
  /** The topic's colour, for the outline and the fill (Manasa, 2026-12-16). */
  color: string;
}

export function FavoriteButton({ exerciseId, color }: FavoriteButtonProps) {
  const favorites = useFavorites();
  const saved = favorites.isFavorite(exerciseId);

  return (
    <Pressable
      onPress={() => favorites.toggle(exerciseId)}
      disabled={!favorites.loaded}
      accessibilityRole="button"
      accessibilityLabel={saved ? en.exercises.unfavoriteLabel : en.exercises.favoriteLabel}
      accessibilityState={{ selected: saved }}
      hitSlop={8}
      className="size-11 items-center justify-center active:opacity-70"
    >
      <Ionicons name={saved ? 'heart' : 'heart-outline'} size={22} color={color} />
    </Pressable>
  );
}
