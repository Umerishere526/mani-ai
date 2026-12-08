// ABOUTME: Library screen — a heading, then the client's topics in her order, two to a row, each card in its topic's
// ABOUTME: colour with its featured exercise. Read from GET /v1/exercises/topics and GET /v1/exercises.

import { useState } from "react";
import { ScrollView, View, type NativeScrollEvent, type NativeSyntheticEvent } from "react-native";
import { AppHeader, ScreenBackground, Text } from "@/components/shared";
import { LibraryLoading, TopicCard } from "@/components/exercises";
import { useLoad } from "@/hooks/useLoad";
import { getExercises, getTopics } from "@/lib/api/exercises";
import en from "@/dictionaries/en.json";
import { featuredByTopic, pairs } from "@/lib/library";

export default function ExerciseCategoriesScreen() {
  const [isScrolled, setIsScrolled] = useState(false);
  const topics = useLoad("topics", getTopics);
  const catalog = useLoad("catalog", getExercises);
  const featured = featuredByTopic(catalog.data ?? []);

  const handleScroll = (event: NativeSyntheticEvent<NativeScrollEvent>) => {
    setIsScrolled(event.nativeEvent.contentOffset.y > 0);
  };

  return (
    <View className="flex-1 bg-primary-900">
      <ScreenBackground />
      <AppHeader hideBorder={!isScrolled} />
      <ScrollView
        className="flex-1 px-5 pt-4"
        contentContainerStyle={{ paddingBottom: 28 }}
        onScroll={handleScroll}
        scrollEventThrottle={16}
      >
        <Text className="mb-1 font-sans-medium text-[30px] tracking-tight text-pearl" accessibilityRole="header">
          {en.exercises.libraryTitle}
        </Text>
        <Text className="mb-[22px] text-base text-sage">{en.exercises.librarySubtitle}</Text>
        {topics.data === null ? (
          <LibraryLoading failed={topics.failed} onRetry={topics.retry} />
        ) : (
          <View className="gap-2.5">
            {pairs(topics.data).map((row) => (
              <View key={row[0].id} className="flex-row gap-2.5">
                {row.map((topic) => (
                  <TopicCard key={topic.id} topic={topic} featured={featured.get(topic.id)} />
                ))}
                {row.length === 1 ? <View className="flex-1" /> : null}
              </View>
            ))}
          </View>
        )}
        <Text className="mt-6 text-center text-base text-sage">{en.exercises.comingSoon}</Text>
      </ScrollView>
    </View>
  );
}
