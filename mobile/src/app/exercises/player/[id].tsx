// ABOUTME: Exercise player screen in its three states (Phase 2 lookbook, Individual Exercise Screens): title and
// ABOUTME: description over the small formation; the formation enlarged and moving with the controls; at rest with the thumbs.

import { useEffect } from "react";
import { router, useLocalSearchParams } from "expo-router";
import { useWindowDimensions, View } from "react-native";
import Animated, { FadeOut } from "react-native-reanimated";
import { AppHeader, BottomNav, ProgressBar, ScreenBackground } from "@/components/shared";
import { BodyText, Heading } from "@/components/onboarding";
import { ExerciseFeedback, FavoriteButton, LibraryLoading, PlaybackBar, PlayerControls, PlayerFormation } from "@/components/exercises";
import { useExercisePlayback } from "@/hooks/useExercisePlayback";
import { useExerciseRating } from "@/hooks/useExerciseRating";
import { useLoad } from "@/hooks/useLoad";
import { getExercise } from "@/lib/api/exercises";
import { formationType } from "@/lib/dot-formations";
import { recordRecentExercise } from "@/lib/recent-exercises";
import { topicColor } from "@/lib/tokens";
import en from "@/dictionaries/en.json";

const MAX_FORMATION_SIZE = 360;
const SKIP_SECONDS = 15;

export default function ExercisePlayerScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { width, height } = useWindowDimensions();
  const loaded = useLoad(id ?? null, () => getExercise(id ?? ""));
  const exercise = loaded.data;
  const playback = useExercisePlayback(exercise?.audioUrl ?? null, (exercise?.durationMinutes ?? 0) * 60);
  const feedback = useExerciseRating(id ?? "");
  const formationSize = Math.min(width - 48, MAX_FORMATION_SIZE, height * 0.4);

  useEffect(() => {
    if (id) void recordRecentExercise(id);
  }, [id]);

  return (
    <View className="flex-1 bg-primary-900">
      <ScreenBackground />
      <AppHeader
        showBack
        hideBorder
        onBack={() => router.back()}
        onNewChatPress={() => router.push({ pathname: "/chat", params: { requestNewThread: "true" } })}
      />
      <View className="px-6">
        <ProgressBar progress={playback.progress} fillClassName="bg-primary-200" accessibilityLabel={en.exercises.exerciseProgressLabel} />
      </View>
      {exercise ? (
        <View className="flex-1 items-center px-6 pb-4">
          <View className="mt-5 flex-row items-center">
            <Heading level={2} className="text-center">{exercise.title}</Heading>
            <View className="absolute -right-12">
              <FavoriteButton exerciseId={exercise.id} />
            </View>
          </View>
          {playback.hasStarted ? null : (
            <Animated.View exiting={FadeOut.duration(400)}>
              <BodyText className="mt-2 max-w-[260px] text-center text-[12px] leading-[18px]">{exercise.description}</BodyText>
            </Animated.View>
          )}

          <View className="flex-1 items-center justify-center">
            <PlayerFormation
              type={formationType(exercise.type)}
              rgb={topicColor(exercise.category)}
              size={formationSize}
              enlarged={playback.hasStarted}
              playing={playback.isPlaying}
              resting={playback.isComplete}
            />
          </View>

          <PlaybackBar progress={playback.progress} elapsedSeconds={playback.elapsedSeconds} totalSeconds={playback.totalSeconds} />
          <View className="mt-4 h-14 justify-center">
            {playback.isComplete ? (
              <ExerciseFeedback rating={feedback.rating} onRate={feedback.rate} />
            ) : exercise.recorded ? (
              <PlayerControls
                isPlaying={playback.isPlaying}
                onToggle={playback.togglePlayback}
                onRewind={() => playback.seekBy(-SKIP_SECONDS)}
                onForward={() => playback.seekBy(SKIP_SECONDS)}
              />
            ) : null}
          </View>
        </View>
      ) : (
        <View className="flex-1 items-center justify-center">
          <LibraryLoading failed={loaded.failed} onRetry={loaded.retry} />
        </View>
      )}
      <BottomNav active="library" />
    </View>
  );
}
