// ABOUTME: Picks an exercise up where it was left: seeks there once the recording has loaded, and keeps the place
// ABOUTME: when they pause or leave the player, forgetting it once the exercise is finished (Manasa, 2026-12-15).

import { useEffect, useRef } from 'react';
import type { AudioPlayer, AudioStatus } from 'expo-audio';
import { startingPoint } from '@/lib/exercise-position';
import { keepPosition, readPosition } from '@/lib/exercise-positions-store';

export function useRememberedPosition(exerciseId: string | null, player: AudioPlayer, status: AudioStatus, isComplete: boolean) {
  const restored = useRef(false);
  // The latest place and whether it was finished, for keeping the place as the player closes.
  const left = useRef({ seconds: 0, finished: false });
  const loaded = status.isLoaded && status.duration > 0;

  useEffect(() => {
    left.current = { seconds: status.currentTime, finished: isComplete };
  }, [status.currentTime, isComplete]);

  useEffect(() => {
    if (!exerciseId || !loaded || restored.current) return;
    restored.current = true;
    readPosition(exerciseId).then((seconds) => {
      const at = startingPoint(seconds, status.duration);
      if (at > 0) player.seekTo(at);
    });
  }, [exerciseId, loaded, player, status.duration]);

  useEffect(() => {
    if (exerciseId && isComplete) void keepPosition(exerciseId, null);
  }, [exerciseId, isComplete]);

  useEffect(() => {
    if (exerciseId && !status.playing && !isComplete && status.currentTime > 0) void keepPosition(exerciseId, status.currentTime);
    // Only a pause keeps the place; the position moving while it plays does not.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [exerciseId, status.playing]);

  useEffect(
    () => () => {
      if (exerciseId && !left.current.finished && left.current.seconds > 0) void keepPosition(exerciseId, left.current.seconds);
    },
    [exerciseId],
  );
}
