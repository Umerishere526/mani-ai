// ABOUTME: The animated dot formation that stands for an exercise type (Phase 2 lookbook, Exercise Types): one shape
// ABOUTME: and motion per type, in monochromatic shades of the topic's colour. Drawn with Skia on the UI thread.

import { View } from 'react-native';

export type FormationType = 'breathing' | 'meditation' | 'visualization' | 'insight' | 'stories' | 'movement';

export interface DotFormationProps {
  type: FormationType;
  /** Width and height in points. */
  size: number;
  /** The topic's colour as "r, g, b"; the dots use lighter and darker shades of it. */
  rgb: string;
  /** Animating (during playback) or holding its resting state. */
  playing?: boolean;
  /** The completion state: four monochromatic shades, no motion. */
  resting?: boolean;
  accessibilityLabel?: string;
}

export function DotFormation({ size, accessibilityLabel }: DotFormationProps) {
  return <View style={{ width: size, height: size }} accessibilityLabel={accessibilityLabel} accessible />;
}
