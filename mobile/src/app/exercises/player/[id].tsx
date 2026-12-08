// ABOUTME: Exercise player screen — title, type and length, description, MANI's spirit in the topic's colour, the
// ABOUTME: elapsed/total time and a round play button, and thumbs up or down once the recording ends.

import { router, useLocalSearchParams } from "expo-router";
import { useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { ScreenBackground, Text } from "@/components/shared";
import { ExerciseFeedback, LibraryLoading, PlayerBackButton, PlayerControls, Spirit } from "@/components/exercises";
import { useExercisePlayback } from "@/hooks/useExercisePlayback";
import { useExerciseRating } from "@/hooks/useExerciseRating";
import { useLoad } from "@/hooks/useLoad";
import { getExercise } from "@/lib/api/exercises";
import { withLength } from "@/lib/utils";

const MAX_SPIRIT_SIZE = 440;

export default function ExercisePlayerScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const insets = useSafeAreaInsets();
  const { width, height } = useWindowDimensions();
  const loaded = useLoad(id ?? null, () => getExercise(id ?? ""));
  const exercise = loaded.data;
  const playback = useExercisePlayback(exercise?.audioUrl ?? null, (exercise?.durationMinutes ?? 0) * 60);
  const feedback = useExerciseRating(id ?? "");
  const spiritSize = Math.min(width, MAX_SPIRIT_SIZE, height * 0.48);

  return (
    <View className="flex-1">
      <ScreenBackground />
      <PlayerBackButton onPress={() => router.back()} />
      {exercise ? (
        <View className="flex-1 items-center px-[22px]" style={{ paddingTop: insets.top + 60, paddingBottom: insets.bottom + 30 }}>
          <Text className="mt-2 mb-0.5 text-center font-sans-medium text-[26px] text-pearl" accessibilityRole="header">
            {exercise.title}
          </Text>
          <Text className="text-center text-[15px] text-stone">{withLength(exercise.type, exercise.durationMinutes)}</Text>
          <Text className="mt-2.5 max-w-[290px] text-center text-[15px] leading-[22px] text-mist">{exercise.description}</Text>

          <View className="w-full flex-1 items-center justify-center">
            <Spirit size={spiritSize} voice={playback.voice} />
            {playback.isComplete ? <ExerciseFeedback rating={feedback.rating} onRate={feedback.rate} /> : null}
          </View>

          {exercise.recorded ? (
            <PlayerControls
              hasStarted={playback.hasStarted}
              isPlaying={playback.isPlaying}
              elapsedSeconds={playback.elapsedSeconds}
              totalSeconds={playback.totalSeconds}
              onToggle={playback.togglePlayback}
            />
          ) : null}
        </View>
      ) : (
        <View className="flex-1 items-center justify-center">
          <LibraryLoading failed={loaded.failed} onRetry={loaded.retry} />
        </View>
      )}
    </View>
  );
}
