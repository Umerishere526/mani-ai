// ABOUTME: The breathing screen's ring: a dark shadow-green track with a moss arc filling clockwise from the top as `progress`
// ABOUTME: rises, the whole ring swelling slowly on the in-breath and settling on the out-breath, words inside.

import type { ReactNode } from 'react';
import { View } from 'react-native';
import { Canvas, Circle, Group, Path, Skia, useClock } from '@shopify/react-native-skia';
import { useDerivedValue, useReducedMotion, type SharedValue } from 'react-native-reanimated';
import en from '@/dictionaries/en.json';
import { RING_BREATH, breathFullness } from '@/lib/spirit-breath';
import { colors } from '@/lib/tokens';

const STROKE_OF_SIZE = 0.088;
/** How much larger the ring is at the top of a breath than at rest. */
const BREATH_SCALE = 0.04;

export interface BreathingRingProps {
  /** The ring's outer diameter in points. */
  size: number;
  /** How full the arc is, 0 to 1. */
  progress: SharedValue<number>;
  children?: ReactNode;
}

export default function BreathingRing({ size, progress, children }: BreathingRingProps) {
  const clock = useClock();
  const calm = useReducedMotion();
  const stroke = size * STROKE_OF_SIZE;
  const centre = size / 2;
  // The ring's outer edge at the top of its breath stays inside the canvas, so the canvas never crops it.
  const radius = centre / (1 + BREATH_SCALE) - stroke / 2;
  const bounds = { x: centre - radius, y: centre - radius, width: radius * 2, height: radius * 2 };

  const arc = useDerivedValue(() => Skia.PathBuilder.Make().addArc(bounds, -90, 360 * progress.get()).detach());

  const breathing = useDerivedValue(() => {
    const scale = calm ? 1 : 1 + BREATH_SCALE * breathFullness(clock.get() / 1000, RING_BREATH);
    return [{ scale }];
  });

  return (
    <View style={{ width: size, height: size }} accessibilityLabel={en.onboarding.breath.ringLabel} accessible>
      <Canvas style={{ width: size, height: size }}>
        <Group transform={breathing} origin={{ x: centre, y: centre }}>
          <Circle cx={centre} cy={centre} r={radius} color={colors.shadow} style="stroke" strokeWidth={stroke} />
          <Path path={arc} color={colors.moss} style="stroke" strokeWidth={stroke} strokeCap="round" />
        </Group>
      </Canvas>
      <View className="absolute inset-0 items-center justify-center">{children}</View>
    </View>
  );
}
