// ABOUTME: The animated dot formation that stands for an exercise type (Phase 2 lookbook, Exercise Types): one shape
// ABOUTME: and motion per type, in the type's dot colour and the topic's completion shades, drawn with Skia on the UI thread.

import { memo } from 'react';
import { Canvas, Picture, createPicture } from '@shopify/react-native-skia';
import { useDerivedValue } from 'react-native-reanimated';
import { useFormationMotion } from '@/hooks/useFormationMotion';
import { drawDotFormation } from '@/lib/dot-formation-draw';
import type { FormationType } from '@/lib/dot-formations';
import { parseHex } from '@/lib/dot-shades';

export interface DotFormationProps {
  type: FormationType;
  /** Width and height in points. */
  size: number;
  /** The dots' colour while the formation moves, as "#RRGGBB". */
  color: string;
  /** The four shades the formation settles into at rest, lightest first. */
  completion: readonly string[];
  /** Animating (during playback) or holding a gentle idle. */
  playing?: boolean;
  /** The completion state: four monochromatic shades, no motion. */
  resting?: boolean;
  /** Builds the formation again from its start each time this turns true (the player's playback); otherwise it
   * shows fully formed. */
  building?: boolean;
  /** Its place among the exercises of its type in a topic, so no two of them look alike. */
  variant?: number;
  /** Read out instead of the drawing; without one the formation is decorative. */
  accessibilityLabel?: string;
}

function DotFormationCanvas({ type, size, color, completion, playing = false, resting = false, building = false, variant = 0, accessibilityLabel }: DotFormationProps) {
  const { seconds, built, rest } = useFormationMotion(playing, resting, building);
  const moving = parseHex(color);
  const shades = completion.map(parseHex);

  const picture = useDerivedValue(() =>
    createPicture((canvas) => drawDotFormation(canvas, { type, size, seconds: seconds.get(), built: built.get(), variant, moving, completion: shades, rest: rest.get() }), { width: size, height: size }),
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
