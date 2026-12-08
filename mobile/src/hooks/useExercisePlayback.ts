// ABOUTME: Plays an exercise's recording from the signed audio URL, audible even on silent: play/pause, elapsed and
// ABOUTME: total time, progress, completion, replay from the start, and how loud the voice is right now for the spirit.

import { useEffect, useState } from 'react';
import { useEventListener } from 'expo';
import { setAudioModeAsync, useAudioPlayer, useAudioPlayerStatus, useAudioSampleListener } from 'expo-audio';
import { useSharedValue } from 'react-native-reanimated';
import { voiceLevel } from '@/lib/voice-level';

export function useExercisePlayback(audioUrl: string | null, listedSeconds: number) {
  const player = useAudioPlayer(audioUrl ? { uri: audioUrl } : null);
  const status = useAudioPlayerStatus(player);
  const [hasStarted, setHasStarted] = useState(false);
  const [isComplete, setIsComplete] = useState(false);
  // Read by the spirit on the UI thread. Android only samples with microphone permission, which the app does not
  // ask for just to animate, so there it stays 0 and the spirit keeps its resting motion.
  const voice = useSharedValue(0);

  useAudioSampleListener(player, (sample) => {
    voice.set(voiceLevel(sample.channels[0]?.frames ?? []));
  });

  useEffect(() => {
    setAudioModeAsync({ playsInSilentMode: true });
  }, []);

  useEventListener(player, 'playbackStatusUpdate', (update) => {
    if (update.didJustFinish) {
      voice.set(0);
      setIsComplete(true);
    }
  });

  const totalSeconds = status.duration > 0 ? status.duration : listedSeconds;
  const elapsedSeconds = isComplete ? totalSeconds : Math.min(status.currentTime, totalSeconds);

  const togglePlayback = () => {
    if (status.playing) {
      voice.set(0);
      player.pause();
      return;
    }
    setHasStarted(true);
    if (isComplete) {
      setIsComplete(false);
      player.seekTo(0);
    }
    player.play();
  };

  return {
    isPlaying: status.playing,
    hasStarted,
    isComplete,
    elapsedSeconds,
    totalSeconds,
    progress: totalSeconds > 0 ? elapsedSeconds / totalSeconds : 0,
    togglePlayback,
    voice,
  };
}
