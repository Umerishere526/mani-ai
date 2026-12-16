// ABOUTME: A Library topic screen on its monochromatic palette: the topic's own exercises, then those it lists from
// ABOUTME: other topics under each subcategory, two square capsules to a row, each in its exercise type's colour.

import { router, useLocalSearchParams } from "expo-router";
import { Pressable, ScrollView, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { Feather } from "@react-native-vector-icons/feather";
import { BottomNav, Text } from "@/components/shared";
import { ExerciseCapsule, LibraryLoading } from "@/components/exercises";
import { useLoad } from "@/hooks/useLoad";
import { getTopicExercises } from "@/lib/api/exercises";
import { groupBySubcategory, inTypeOrder, pairs, typeVariants } from "@/lib/library";
import { LIBRARY_TEXT, topicPalette } from "@/lib/library-palette";
import en from "@/dictionaries/en.json";

const SCREEN_PADDING = 16;
const GAP = 12;

/** "WorkplaceChallenges" reads "Workplace Challenges" when the screen opens without the topic's title. */
function spaced(id: string): string {
  return id.replace(/(?<=[a-z])(?=[A-Z])/g, " ");
}

export default function ExerciseCategoryScreen() {
  const { category, title } = useLocalSearchParams<{ category: string; title?: string }>();
  const insets = useSafeAreaInsets();
  const { width } = useWindowDimensions();
  const exercises = useLoad(category ?? null, () => getTopicExercises(category ?? ""));
  // Each group lists its breathing exercises first, then meditations, visualizations, stories, insights and movements.
  const groups = groupBySubcategory(exercises.data ?? []).map((group) => ({ ...group, exercises: inTypeOrder(group.exercises) }));
  const variants = typeVariants(groups.flatMap((group) => group.exercises));
  const palette = topicPalette(category ?? "");
  const capsuleSize = (width - SCREEN_PADDING * 2 - GAP) / 2;

  return (
    <View className="flex-1" style={{ backgroundColor: palette.background }}>
      <View style={{ paddingTop: insets.top + 4, paddingHorizontal: SCREEN_PADDING }}>
        <Pressable onPress={() => router.back()} className="-ml-2 size-11 justify-center" hitSlop={8} accessibilityRole="button" accessibilityLabel={en.exercises.backToLibraryLabel}>
          <Feather name="chevron-left" size={26} color={LIBRARY_TEXT.title} />
        </Pressable>
        <Text className="mb-4 font-serif text-[20px] leading-[28px]" style={{ color: LIBRARY_TEXT.title }} accessibilityRole="header">
          {title ?? spaced(category ?? "")}
        </Text>
      </View>
      <ScrollView className="flex-1" contentContainerStyle={{ paddingHorizontal: SCREEN_PADDING, paddingBottom: 24 }}>
        {exercises.data === null ? (
          <LibraryLoading failed={exercises.failed} onRetry={exercises.retry} />
        ) : groups.length === 0 ? (
          <View className="items-center py-8">
            <Text className="font-body text-[14px] text-pearl/80">{en.exercises.comingSoonItem}</Text>
          </View>
        ) : (
          groups.map((group) => (
            <View key={group.subcategory ?? ""} className="mb-3" style={{ gap: GAP }}>
              {group.subcategory ? (
                <Text className="mt-2 font-body text-[11px] uppercase tracking-[1.5px] text-pearl/80" accessibilityRole="header">
                  {group.subcategory}
                </Text>
              ) : null}
              {pairs(group.exercises).map((row) => (
                <View key={row[0]?.id ?? ""} className="flex-row" style={{ gap: GAP }}>
                  {row.map((exercise) => (
                    <ExerciseCapsule key={exercise.id} exercise={exercise} palette={palette} size={capsuleSize} variant={variants.get(exercise.id) ?? 0} />
                  ))}
                </View>
              ))}
            </View>
          ))
        )}
      </ScrollView>
      <BottomNav active="library" topic={{ underline: palette.accent, inactive: LIBRARY_TEXT.muted }} />
    </View>
  );
}
