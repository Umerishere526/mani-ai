// ABOUTME: What the Library Home shows under the search field while something is typed: the matching topics, then
// ABOUTME: the matching exercises, or that nothing matches.

import { Link } from 'expo-router';
import { Pressable, View } from 'react-native';
import { Feather } from '@react-native-vector-icons/feather';
import { Text } from '@/components/shared';
import { topicPalette } from '@/lib/library-palette';
import { colors } from '@/lib/tokens';
import type { LibrarySearch } from '@/lib/library';
import en from '@/dictionaries/en.json';
import { ExerciseRow } from './exercise-row';

export interface SearchResultsProps {
  results: LibrarySearch;
}

function Heading({ children }: { children: string }) {
  return (
    <Text className="mb-1 mt-5 font-body text-[11px] uppercase tracking-[1.5px] text-sage" accessibilityRole="header">
      {children}
    </Text>
  );
}

export function SearchResults({ results }: SearchResultsProps) {
  if (results.topics.length === 0 && results.exercises.length === 0) {
    return <Text className="mt-8 text-center font-body text-[14px] text-sage">{en.exercises.noResults}</Text>;
  }

  return (
    <View>
      {results.topics.length > 0 ? <Heading>{en.exercises.topicsHeading}</Heading> : null}
      {results.topics.map((topic) => (
        <Link key={topic.id} href={{ pathname: '/exercises/[category]', params: { category: topic.id, title: topic.title } }} push asChild>
          <Pressable className="flex-row items-center gap-3 py-3 active:opacity-70" accessibilityRole="button" accessibilityLabel={topic.title} accessibilityHint={en.exercises.topicHint}>
            <View className="size-3 rounded-full" style={{ backgroundColor: topicPalette(topic.id).home }} />
            <Text className="flex-1 font-serif text-[16px] text-pearl">{topic.title}</Text>
            <Feather name="chevron-right" size={18} color={colors.sage} />
          </Pressable>
        </Link>
      ))}
      {results.exercises.length > 0 ? <Heading>{en.exercises.exercisesHeading}</Heading> : null}
      {results.exercises.map((exercise) => (
        <ExerciseRow key={exercise.id} exercise={exercise} />
      ))}
    </View>
  );
}
