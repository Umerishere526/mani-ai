// ABOUTME: Library Home (Phase 2 lookbook, screen 24): search over topics and exercises, suggested terms, Recently
// ABOUTME: Used and Favorites, and the ten topics as square capsules; `recent=1` or `favorites=1` shows that list instead.

import { useState } from "react";
import { router, useLocalSearchParams } from "expo-router";
import { ScrollView, View } from "react-native";
import { AppHeader, BottomNav, Text } from "@/components/shared";
import { LibraryList, LibraryLoading, LibrarySearch, QuickAccess, SearchCapsules, SearchResults, TopicGrid } from "@/components/exercises";
import { useFavorites } from "@/hooks/useFavorites";
import { useLoad } from "@/hooks/useLoad";
import { useRecentExercises } from "@/hooks/useRecentExercises";
import { getExercises, getTopics } from "@/lib/api/exercises";
import { countByTopic, searchLibrary } from "@/lib/library";
import en from "@/dictionaries/en.json";

export default function LibraryHomeScreen() {
  const params = useLocalSearchParams<{ recent?: string; favorites?: string }>();
  const [query, setQuery] = useState("");
  const topics = useLoad("topics", getTopics);
  const catalog = useLoad("catalog", getExercises);
  const recent = useRecentExercises();
  const favorites = useFavorites();
  const list = params.recent === "1" ? "recent" : params.favorites === "1" ? "favorites" : null;
  const searching = query.trim() !== "";

  return (
    <View className="flex-1 bg-primary-900">
      <AppHeader showBack={list !== null} onBack={() => router.back()} transparent />
      <ScrollView className="flex-1 px-5 pt-2" contentContainerStyle={{ paddingBottom: 28 }} keyboardShouldPersistTaps="handled">
        {list !== null ? (
          catalog.data === null ? (
            <LibraryLoading failed={catalog.failed} onRetry={catalog.retry} />
          ) : (
            <LibraryList
              title={list === "recent" ? en.exercises.recentlyUsed : en.exercises.favorites}
              ids={list === "recent" ? recent.ids : favorites.ids}
              catalog={catalog.data}
              emptyText={list === "recent" ? en.exercises.recentEmpty : en.exercises.favoritesEmpty}
            />
          )
        ) : (
          <>
            <Text className="mb-4 mt-2 font-serif text-[30px] leading-[38px] text-pearl" accessibilityRole="header">
              {en.exercises.libraryTitle}
            </Text>
            <LibrarySearch query={query} onChange={setQuery} />
            <View className="mt-3">
              <SearchCapsules active={query} onPick={setQuery} />
            </View>
            {searching ? (
              topics.data === null || catalog.data === null ? (
                <LibraryLoading failed={topics.failed || catalog.failed} onRetry={() => { topics.retry(); catalog.retry(); }} />
              ) : (
                <SearchResults results={searchLibrary(query, topics.data, catalog.data)} />
              )
            ) : (
              <>
                <View className="my-3">
                  <QuickAccess />
                </View>
                {/* The counts come from the catalog, so the grid waits for it rather than showing every topic empty. */}
                {topics.data === null || catalog.data === null ? (
                  <LibraryLoading failed={topics.failed || catalog.failed} onRetry={() => { topics.retry(); catalog.retry(); }} />
                ) : (
                  <TopicGrid topics={topics.data} counts={countByTopic(catalog.data)} />
                )}
              </>
            )}
          </>
        )}
      </ScrollView>
      <BottomNav active="library" />
    </View>
  );
}
