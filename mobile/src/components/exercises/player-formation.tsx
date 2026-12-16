// ABOUTME: The exercise's dot formation on the player: smaller and formed before playback, enlarging and building itself
// ABOUTME: again once the recording starts, animating per type while it plays and settling into its resting shades at the end.

import { useEffect } from 'react';
import Animated, { Easing, useAnimatedStyle, useSharedValue, withTiming } from 'react-native-reanimated';
import type { FormationType } from '@/lib/dot-formations';
import en from '@/dictionaries/en.json';
import { DotFormation } from './dot-formation';

/** The formation's size before playback, against its full size. */
const SMALL_OF_FULL = 0.62;
/** How long it takes to grow to full size once playback starts: gradual (Manasa, 2026-12-16). */
const ENLARGE_MS = 1600;

export interface PlayerFormationProps {
  type: FormationType;
  /** The dots' colour while the formation moves. */
  color: string;
  /** The topic's four shades, lightest first, which the formation colours with and settles into at rest. */
  gradient: readonly string[];
  /** Width and height at full size, in points. */
  size: number;
  enlarged: boolean;
  playing: boolean;
  resting: boolean;
  /** Its place among the exercises of its type in its topic. */
  variant: number;
}

export function PlayerFormation({ type, color, gradient, size, enlarged, playing, resting, variant }: PlayerFormationProps) {
  const scale = useSharedValue(enlarged ? 1 : SMALL_OF_FULL);

  useEffect(() => {
    scale.set(withTiming(enlarged ? 1 : SMALL_OF_FULL, { duration: ENLARGE_MS, easing: Easing.inOut(Easing.cubic) }));
  }, [enlarged, scale]);

  const style = useAnimatedStyle(() => ({ transform: [{ scale: scale.get() }] }));

  return (
    <Animated.View style={style}>
      <DotFormation type={type} size={size} color={color} gradient={gradient} playing={playing} resting={resting} building={enlarged} variant={variant} accessibilityLabel={en.exercises.formationLabel} />
    </Animated.View>
  );
}
