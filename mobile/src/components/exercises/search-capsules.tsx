// ABOUTME: The row of suggested search terms under the Library Home's search field, the same themes as Home's "What's
// ABOUTME: on your mind?" row (Lolly, 2026-12-11), scrolling sideways; tapping one searches for it.

import { Pressable, ScrollView } from 'react-native';
import { Text } from '@/components/shared';
import { cn } from '@/lib/utils';
import en from '@/dictionaries/en.json';

export interface SearchCapsulesProps {
  active: string;
  onPick: (term: string) => void;
}

export function SearchCapsules({ active, onPick }: SearchCapsulesProps) {
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerClassName="gap-2" className="-mx-5 px-5" keyboardShouldPersistTaps="handled">
      {en.home.themes.map((term) => {
        const selected = term === active;
        return (
          <Pressable
            key={term}
            onPress={() => onPick(term)}
            className={cn('h-8 justify-center rounded-full border px-3.5 active:bg-pressed', selected ? 'border-pearl bg-pearl' : 'border-outline')}
            accessibilityRole="button"
            accessibilityLabel={term}
            accessibilityHint={en.exercises.searchTermHint}
            accessibilityState={{ selected }}
          >
            <Text className={cn('font-body text-[12px]', selected ? 'text-primary-900' : 'text-pearl')}>{term}</Text>
          </Pressable>
        );
      })}
    </ScrollView>
  );
}
