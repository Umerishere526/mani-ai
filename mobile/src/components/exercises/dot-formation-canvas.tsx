// ABOUTME: The animated dot formation that stands for an exercise type (Phase 2 lookbook, Exercise Types): one shape
// ABOUTME: and motion per type, in monochromatic shades of the topic's colour, drawn with Skia on the UI thread.

import { memo } from 'react';
import { Canvas, Picture, createPicture } from '@shopify/react-native-skia';
import { useDerivedValue } from 'react-native-reanimated';
import { useFormationMotion } from '@/hooks/useFormationMotion';
import { drawDotFormation } from '@/lib/dot-formation-draw';
import type { FormationType } from '@/lib/dot-formations';
import { parseRgb } from '@/lib/dot-shades';

export interface DotFormationProps {
  type: FormationType;
  /** Width and height in points. */
  size: number;
  /** The topic's colour as "r, g, b"; the dots use lighter and darker shades of it. */
  rgb: string;
  /** Animating (during playback) or holding a gentle idle. */
  playing?: boolean;
  /** The completion state: four monochromatic shades, no motion. */
  resting?: boolean;
  /** Read out instead of the drawing; without one the formation is decorative. */
  accessibilityLabel?: string;
}

function DotFormationCanvas({ type, size, rgb, playing = false, resting = false, accessibilityLabel }: DotFormationProps) {
  const { seconds, rest } = useFormationMotion(playing, resting);
  const base = parseRgb(rgb);

  const picture = useDerivedValue(() =>
    createPicture((canvas) => drawDotFormation(canvas, { type, size, seconds: seconds.get(), base, rest: rest.get() }), { width: size, height: size }),
  );

  return (
    <Canvas
      style={{ width: size, height: size }}
      accessibilityLabel={accessibilityLabel}
      accessible={accessibilityLabel !== undefined}
      accessibilityElementsHidden={accessibilityLabel === undefined}
    >
      <Picture picture={picture} />
    </Canvas>
  );
}

// The player re-renders on each audio status update; only shared values drive the drawing, so the canvas renders
// again only when its own props change.
export default memo(DotFormationCanvas);
