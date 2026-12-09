// ABOUTME: The Library Home's two quick-access capsules, Recently Used and Favorites, each opening its list on
// ABOUTME: the Library route.

import { Link } from 'expo-router';
import { Pressable, View } from 'react-native';
import { Text } from '@/components/shared';
import en from '@/dictionaries/en.json';

const CAPSULES = [
  { params: { recent: '1' }, label: en.exercises.recentlyUsed, hint: en.exercises.recentlyUsedHint, className: 'bg-library-recent' },
  { params: { favorites: '1' }, label: en.exercises.favorites, hint: en.exercises.favoritesHint, className: 'bg-library-favorites' },
] as const;

export function QuickAccess() {
  return (
    <View className="flex-row gap-2.5">
      {CAPSULES.map(({ params, label, hint, className }) => (
        <Link key={label} href={{ pathname: '/exercises', params }} push asChild>
          <Pressable className={`h-9 flex-1 items-center justify-center rounded-full active:opacity-80 ${className}`} accessibilityRole="button" accessibilityLabel={label} accessibilityHint={hint}>
            <Text className="font-body text-[12px] text-pearl">{label}</Text>
          </Pressable>
        </Link>
      ))}
    </View>
  );
}
