// ABOUTME: Eases the spirit's level toward the guide's voice on the UI thread each frame, rising fast and settling
// ABOUTME: slower, so the halo lifts with speech and relaxes in the pauses.

import { useFrameCallback, useSharedValue, type SharedValue } from 'react-native-reanimated';

const MAX_FRAME_SECONDS = 0.05;

export function useSpiritMotion(voice: SharedValue<number>) {
  const level = useSharedValue(0);

  useFrameCallback((frame) => {
    const dt = Math.min(MAX_FRAME_SECONDS, (frame.timeSincePreviousFrame ?? 0) / 1000);
    const target = voice.get();
    const current = level.get();
    level.set(current + (target - current) * Math.min(1, dt * (target > current ? 3 : 1.5)));
  });

  return level;
}
