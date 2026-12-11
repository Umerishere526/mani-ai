// ABOUTME: The Library Home's search field: a magnifier and the query in Avenir inside a thin outline, as the lookbook's mockups draw it, and a
// ABOUTME: clear button once something is typed.

import { Pressable, View } from 'react-native';
import { Feather } from '@react-native-vector-icons/feather';
import { TextInput } from '@/components/shared';
import { colors } from '@/lib/tokens';
import en from '@/dictionaries/en.json';

export interface LibrarySearchProps {
  query: string;
  onChange: (query: string) => void;
}

export function LibrarySearch({ query, onChange }: LibrarySearchProps) {
  return (
    <View className="h-10 flex-row items-center rounded-full border border-sage/50 px-4">
      <Feather name="search" size={14} color={colors.sage} />
      <TextInput
        value={query}
        onChangeText={onChange}
        placeholder={en.exercises.searchPlaceholder}
        placeholderTextColor={colors.sage}
        className="ml-2 flex-1 py-0 font-body text-[12px] leading-4 text-pearl"
        autoCorrect={false}
        returnKeyType="search"
        accessibilityLabel={en.exercises.searchLabel}
      />
      {query ? (
        <Pressable onPress={() => onChange('')} hitSlop={10} accessibilityRole="button" accessibilityLabel={en.exercises.clearSearchLabel}>
          <Feather name="x" size={14} color={colors.sage} />
        </Pressable>
      ) : null}
    </View>
  );
}
