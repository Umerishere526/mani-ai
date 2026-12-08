// ABOUTME: A Library topic screen on its monochromatic palette: the topic's own exercises, then those it lists from
// ABOUTME: other topics under each subcategory, two square capsules to a row, each in its own shade of the topic colour.

import { router, useLocalSearchParams } from "expo-router";
import { Pressable, ScrollView, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { Feather } from "@react-native-vector-icons/feather";
import { BottomNav, Text } from "@/components/shared";
import { ExerciseCapsule, LibraryLoading } from "@/components/exercises";
import { useLoad } from "@/hooks/useLoad";
import { getTopicExercises } from "@/lib/api/exercises";
import { groupBySubcategory, pairs } from "@/lib/library";
import { topicPalette } from "@/lib/library-palette";
import { colors, topicColor } from "@/lib/tokens";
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
  const groups = groupBySubcategory(exercises.data ?? []);
  const rgb = topicColor(category ?? "");
  const palette = topicPalette(category ?? "", rgb, exercises.data?.length ?? 1);
  const shadeOf = new Map((exercises.data ?? []).map((exercise, index) => [exercise.id, palette.capsules[index] ?? palette.background]));
  const capsuleSize = (width - SCREEN_PADDING * 2 - GAP) / 2;

  return (
    <View className="flex-1" style={{ backgroundColor: palette.background }}>
      <View style={{ paddingTop: insets.top + 4, paddingHorizontal: SCREEN_PADDING }}>
        <Pressable onPress={() => router.back()} className="-ml-2 size-11 justify-center" hitSlop={8} accessibilityRole="button" accessibilityLabel={en.exercises.backToLibraryLabel}>
          <Feather name="chevron-left" size={26} color={colors.pearl} />
        </Pressable>
        <Text className="mb-4 font-serif text-[26px] leading-[34px] text-pearl" accessibilityRole="header">
          {title ?? spaced(category ?? "")}
        </Text>
      </View>
      <ScrollView className="flex-1" contentContainerStyle={{ paddingHorizontal: SCREEN_PADDING, paddingBottom: 24 }}>
        {exercises.data === null ? (
          <LibraryLoading failed={exercises.failed} onRetry={exercises.retry} />
        ) : groups.length === 0 ? (
          <View className="items-center py-8">
            <Text className="font-body text-[14px] text-pearl/80">{en.exercises.empty}</Text>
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
                    <ExerciseCapsule key={exercise.id} exercise={exercise} color={shadeOf.get(exercise.id) ?? palette.background} rgb={rgb} size={capsuleSize} />
                  ))}
                </View>
              ))}
            </View>
          ))
        )}
      </ScrollView>
      <BottomNav active="library" />
    </View>
  );
}
