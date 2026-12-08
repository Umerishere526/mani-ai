// ABOUTME: mani's spirit drawn with Skia: a dark centre in a layered halo, breathing in a slow, resting rhythm,
// ABOUTME: redrawn every frame on the UI thread, held at rest under reduced motion.

import { memo } from 'react';
import { Canvas, Picture, createPicture, useClock } from '@shopify/react-native-skia';
import { useDerivedValue, useReducedMotion } from 'react-native-reanimated';
import { drawSpirit } from '@/lib/spirit';
import en from '@/dictionaries/en.json';

export interface SpiritProps {
  /** Width and height in points. */
  size: number;
  accessibilityLabel?: string;
}

function SpiritCanvas({ size, accessibilityLabel = en.exercises.spiritLabel }: SpiritProps) {
  const clock = useClock();
  const calm = useReducedMotion();

  const picture = useDerivedValue(() =>
    createPicture((canvas) => drawSpirit(canvas, { width: size, seconds: clock.get() / 1000, calm }), { width: size, height: size }),
  );

  return (
    <Canvas style={{ width: size, height: size }} accessibilityLabel={accessibilityLabel} accessible>
      <Picture picture={picture} />
    </Canvas>
  );
}

// Skia rebuilds its drawing on every render, which jolts the animation, so the spirit only renders again when its size
// changes.
export default memo(SpiritCanvas);
