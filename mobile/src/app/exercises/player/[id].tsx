// ABOUTME: Exercise player screen in its three states (Phase 2 lookbook, Individual Exercise Screens): title and
// ABOUTME: description over the small formation; the formation enlarged and moving with the controls; at rest with the thumbs.

import { useEffect } from "react";
import { router, useLocalSearchParams } from "expo-router";
import { useWindowDimensions, View } from "react-native";
import Animated, { FadeOut, LinearTransition } from "react-native-reanimated";
import { AppHeader, BottomNav } from "@/components/shared";
import { cn, titleLines } from "@/lib/utils";
import { BodyText, Heading } from "@/components/onboarding";
import { ExerciseFeedback, FavoriteButton, LibraryLoading, PlaybackBar, PlayerControls, PlayerFormation } from "@/components/exercises";
import { useExercisePlayback } from "@/hooks/useExercisePlayback";
import { useExerciseRating } from "@/hooks/useExerciseRating";
import { useLoad } from "@/hooks/useLoad";
import { getExercise } from "@/lib/api/exercises";
import { formationType } from "@/lib/dot-formations";
import { LIBRARY_TEXT, topicPalette } from "@/lib/library-palette";
import { recordRecentExercise } from "@/lib/recent-exercises";

const MAX_FORMATION_SIZE = 360;
const SKIP_SECONDS = 15;
/** The description fades out first; the title then moves down into the room it left. */
const DESCRIPTION_FADE_MS = 250;
const TITLE_MOVE_MS = 450;

export default function ExercisePlayerScreen() {
  const { id, topic, type: typeName, variant } = useLocalSearchParams<{ id: string; topic?: string; type?: string; variant?: string }>();
  const { width, height } = useWindowDimensions();
  const loaded = useLoad(id ?? null, () => getExercise(id ?? ""));
  const exercise = loaded.data;
  const playback = useExercisePlayback(exercise?.id ?? null, exercise?.audioUrl ?? null, (exercise?.durationMinutes ?? 0) * 60);
  const feedback = useExerciseRating(id ?? "");
  const formationSize = Math.min(width - 48, MAX_FORMATION_SIZE, height * 0.4);
  const type = formationType(exercise?.type ?? typeName ?? null);
  const palette = topicPalette(exercise?.category ?? topic ?? "");

  useEffect(() => {
    if (id) void recordRecentExercise(id);
  }, [id]);

  return (
    <View className="flex-1" style={{ backgroundColor: palette.capsules[type] }}>
      <AppHeader
        showBack
        transparent
        iconColor={LIBRARY_TEXT.title}
        onBack={() => router.back()}
        showWordmark={false}
        onNewChatPress={() => router.push({ pathname: "/chat", params: { requestNewThread: "true" } })}
      />
      {exercise ? (
        <View className="flex-1 items-center px-6 pb-10">
          {/* Title and heart as one group, padded on the left by the heart's width and gap so the title sits over the
              formation's centre (Manasa, 2026-12-16); once it plays the title moves closer to the formation, only
              after the description has faded, so the two never overlap. */}
          <Animated.View
            layout={LinearTransition.delay(DESCRIPTION_FADE_MS).duration(TITLE_MOVE_MS)}
            className={cn("flex-row items-center justify-center gap-1 pl-12", playback.hasStarted ? "mt-16" : "mt-10")}
          >
            <Heading level={2} className="shrink text-center text-[25px] leading-[32px]" style={{ color: LIBRARY_TEXT.title }}>
              {titleLines(exercise.title)}
            </Heading>
            <FavoriteButton exerciseId={exercise.id} color={palette.accent} />
          </Animated.View>
          {playback.hasStarted ? null : (
            <Animated.View exiting={FadeOut.duration(DESCRIPTION_FADE_MS)}>
              <BodyText className="mt-9 max-w-[280px] text-center text-[15px] leading-[22px]" style={{ color: palette.description }}>
                {exercise.description}
              </BodyText>
            </Animated.View>
          )}

          <View className="flex-1 items-center justify-center">
            <PlayerFormation
              type={type}
              variant={Number(variant ?? 0)}
              color={palette.dots[type]}
              gradient={palette.gradients[type]}
              size={formationSize}
              enlarged={playback.hasStarted}
              run={playback.run}
              playing={playback.isPlaying}
              resting={playback.isComplete}
            />
          </View>

          <PlaybackBar progress={playback.progress} elapsedSeconds={playback.elapsedSeconds} totalSeconds={playback.totalSeconds} color={palette.accent} timerColor={palette.timer} onSeek={playback.seekTo} />
          <View className="mt-4 h-14 justify-center">
            {playback.isComplete ? (
              <ExerciseFeedback rating={feedback.rating} onRate={feedback.rate} />
            ) : exercise.recorded ? (
              <PlayerControls
                isPlaying={playback.isPlaying}
                onToggle={playback.togglePlayback}
                onRewind={() => playback.seekBy(-SKIP_SECONDS)}
                onForward={() => playback.seekBy(SKIP_SECONDS)}
                buttonColor={palette.playButton}
              />
            ) : null}
          </View>
        </View>
      ) : (
        <View className="flex-1 items-center justify-center">
          <LibraryLoading failed={loaded.failed} onRetry={loaded.retry} color={palette.accent} />
        </View>
      )}
      <BottomNav active="library" topic={{ underline: palette.accent, inactive: palette.timer }} />
    </View>
  );
}
