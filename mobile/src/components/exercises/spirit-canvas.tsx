// ABOUTME: mani's spirit drawn with Skia: a dark centre in a layered halo, breathing in an eight-second rhythm and
// ABOUTME: lifting with the guide's voice, redrawn every frame on the UI thread, held at rest under reduced motion.

import { memo } from 'react';
import { Canvas, Picture, createPicture, useClock } from '@shopify/react-native-skia';
import { useDerivedValue, useReducedMotion, type SharedValue } from 'react-native-reanimated';
import { useSpiritMotion } from '@/hooks/useSpiritMotion';
import { drawSpirit } from '@/lib/spirit';
import en from '@/dictionaries/en.json';

export interface SpiritProps {
  /** Width and height in points. */
  size: number;
  /** How loud the guide's voice is right now, 0 to 0.6. */
  voice: SharedValue<number>;
  accessibilityLabel?: string;
}

function SpiritCanvas({ size, voice, accessibilityLabel = en.exercises.spiritLabel }: SpiritProps) {
  const clock = useClock();
  const calm = useReducedMotion();
  const level = useSpiritMotion(voice);

  const picture = useDerivedValue(() =>
    createPicture((canvas) => drawSpirit(canvas, { width: size, seconds: clock.get() / 1000, level: level.get(), calm }), { width: size, height: size }),
  );

  return (
    <Canvas style={{ width: size, height: size }} accessibilityLabel={accessibilityLabel} accessible>
      <Picture picture={picture} />
    </Canvas>
  );
}

// Skia rebuilds its drawing on every render, which jolts the animation; the player re-renders on each audio status
// update, so the spirit only renders again when its size changes.
export default memo(SpiritCanvas);
