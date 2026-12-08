// ABOUTME: The name screen's gradient, onboarding's one gradient screen: a soft round green light above the question,
// ABOUTME: fading into the brand green, opening out from the flat green as the screen arrives.

import { useEffect, useState } from 'react';
import { StyleSheet, View, type LayoutChangeEvent } from 'react-native';
import { Canvas, Rect, RadialGradient, vec } from '@shopify/react-native-skia';
import { Easing, useDerivedValue, useReducedMotion, useSharedValue, withTiming } from 'react-native-reanimated';
import { colors } from '@/lib/tokens';

/** The light's centre, as a share of the height, and its reach, as a share of the width: measured from the lookbook's
 * name screen, where a round light sits above the question and fades out about half a screen-width from its centre. */
const CENTRE_Y = 0.18;
const RADIUS_OF_WIDTH = 0.55;
/** The lookbook mockup's light, sampled from its centre outward. */
const COLOURS = ['#5E945C', '#528852', '#30673A', '#1A4D29', colors.primary[900]];
const STOPS = [0, 0.2, 0.42, 0.65, 1];
/** How small the light starts before it opens out, and how long that takes. */
const START_SCALE = 0.2;
const EXPAND_MS = 1600;

export default function GradientBackdrop() {
  const calm = useReducedMotion();
  const [size, setSize] = useState<{ width: number; height: number } | null>(null);
  const opened = useSharedValue(calm ? 1 : START_SCALE);

  useEffect(() => {
    if (!calm) opened.set(withTiming(1, { duration: EXPAND_MS, easing: Easing.out(Easing.cubic) }));
  }, [calm, opened]);

  const onLayout = (event: LayoutChangeEvent) => {
    const { width, height } = event.nativeEvent.layout;
    setSize((current) => (current?.width === width && current?.height === height ? current : { width, height }));
  };
  const width = size?.width ?? 0;
  const radius = useDerivedValue(() => width * RADIUS_OF_WIDTH * opened.get());
  const centre = size ? vec(size.width / 2, size.height * CENTRE_Y) : vec(0, 0);

  return (
    <View style={StyleSheet.absoluteFill} onLayout={onLayout} pointerEvents="none" aria-hidden>
      {size ? (
        <Canvas style={StyleSheet.absoluteFill}>
          <Rect x={0} y={0} width={size.width} height={size.height} color={colors.primary[900]}>
            <RadialGradient c={centre} r={radius} colors={COLOURS} positions={STOPS} />
          </Rect>
        </Canvas>
      ) : null}
    </View>
  );
}
