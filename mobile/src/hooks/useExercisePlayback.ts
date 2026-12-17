// ABOUTME: Plays an exercise's recording from the signed audio URL, audible on silent and with the screen locked: play/pause, 15-second
// ABOUTME: skips, a chosen starting point, the place it was left, elapsed and total time, progress, completion, and replay.

import { useEffect, useState } from 'react';
import { useEventListener } from 'expo';
import { setAudioModeAsync, useAudioPlayer, useAudioPlayerStatus } from 'expo-audio';
import { useRememberedPosition } from './useRememberedPosition';

export function useExercisePlayback(exerciseId: string | null, audioUrl: string | null, listedSeconds: number) {
  const player = useAudioPlayer(audioUrl ? { uri: audioUrl } : null);
  const status = useAudioPlayerStatus(player);
  // Counts the first start, each replay and each seek once playback has begun, from 0 before the first: the formation
  // starts its motion again from the beginning on each (Manasa, 2026-12-16). Resuming after a pause carries on.
  const [run, setRun] = useState(0);
  const [isComplete, setIsComplete] = useState(false);

  // Keeps playing with the screen locked, as most exercises ask the person to close their eyes (Manasa, 2026-12-16).
  useEffect(() => {
    setAudioModeAsync({ playsInSilentMode: true, shouldPlayInBackground: true });
  }, []);

  useEventListener(player, 'playbackStatusUpdate', (update) => {
    if (update.didJustFinish) setIsComplete(true);
  });
  useRememberedPosition(exerciseId, player, status, isComplete);

  const totalSeconds = status.duration > 0 ? status.duration : listedSeconds;
  const elapsedSeconds = isComplete ? totalSeconds : Math.min(status.currentTime, totalSeconds);

  const togglePlayback = () => {
    if (status.playing) {
      player.pause();
      return;
    }
    if (run === 0 || isComplete) setRun((count) => count + 1);
    if (isComplete) {
      setIsComplete(false);
      player.seekTo(0);
    }
    player.play();
  };

  /** Moves the recording by `seconds`, back or ahead, held within its length. */
  const seekBy = (seconds: number) => {
    if (run > 0) setRun((count) => count + 1);
    player.seekTo(Math.min(totalSeconds, Math.max(0, status.currentTime + seconds)));
  };

  /** Moves the recording to `position`, 0 its start and 1 its end, before or during playback. */
  const seekTo = (position: number) => {
    setIsComplete(false);
    if (run > 0) setRun((count) => count + 1);
    player.seekTo(position * totalSeconds);
  };

  return {
    isPlaying: status.playing,
    hasStarted: run > 0,
    run,
    isComplete,
    elapsedSeconds,
    totalSeconds,
    progress: totalSeconds > 0 ? elapsedSeconds / totalSeconds : 0,
    togglePlayback,
    seekBy,
    seekTo,
  };
}
