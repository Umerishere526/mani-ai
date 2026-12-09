// ABOUTME: The heart beside an exercise's title on the player that saves it to, or removes it from, the person's
// ABOUTME: Favorites on the device; filled while it is saved.

import { Pressable } from 'react-native';
import { Feather } from '@react-native-vector-icons/feather';
import { useFavorites } from '@/hooks/useFavorites';
import { colors } from '@/lib/tokens';
import en from '@/dictionaries/en.json';

export interface FavoriteButtonProps {
  exerciseId: string;
}

export function FavoriteButton({ exerciseId }: FavoriteButtonProps) {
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
      <Feather name="heart" size={20} color={saved ? colors.primary[200] : colors.sage} />
    </Pressable>
  );
}
