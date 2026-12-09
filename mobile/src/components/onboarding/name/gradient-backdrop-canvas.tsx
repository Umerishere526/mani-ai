// ABOUTME: The name screen's gradient, onboarding's one gradient screen: the lookbook's tonal greens running from deep
// ABOUTME: behind the question to the accent green where the name is typed, with soft glows, opening out as it arrives.

import { useEffect, useState } from 'react';
import { StyleSheet, View, type LayoutChangeEvent } from 'react-native';
import { Canvas, LinearGradient, RadialGradient, Rect, vec } from '@shopify/react-native-skia';
import { Easing, useDerivedValue, useReducedMotion, useSharedValue, withTiming } from 'react-native-reanimated';
import { colors } from '@/lib/tokens';

/** The family reaches its lightest a little above the keyboard, so the light part stays in view while typing. */
const LIGHTEST_AT = 0.66;
const POSITIONS = colors.maniGreens.map((_, index) => (index / (colors.maniGreens.length - 1)) * LIGHTEST_AT);
/** Soft glows over the bands, as the inspiration's colours drift rather than stripe: deeper at the top right, the
 * accent green at the left where the name sits. */
const DEEP_GLOW = ['rgba(14,46,30,0.55)', 'rgba(14,46,30,0)'];
const LIGHT_GLOW = ['rgba(71,102,78,0.45)', 'rgba(71,102,78,0)'];
/** The flat green of the screen before, drawn over the gradient with a clear centre that widens until it is gone. */
const REVEAL = ['rgba(14,46,30,0)', 'rgba(14,46,30,0)', colors.primary[900]];
const REVEAL_STOPS = [0, 0.7, 1];
const REVEAL_MS = 1600;

export default function GradientBackdrop() {
  const calm = useReducedMotion();
  const [size, setSize] = useState<{ width: number; height: number } | null>(null);
  const opened = useSharedValue(calm ? 1 : 0);

  useEffect(() => {
    if (!calm) opened.set(withTiming(1, { duration: REVEAL_MS, easing: Easing.out(Easing.cubic) }));
  }, [calm, opened]);

  const onLayout = (event: LayoutChangeEvent) => {
    const { width, height } = event.nativeEvent.layout;
    setSize((current) => (current?.width === width && current?.height === height ? current : { width, height }));
  };
  const width = size?.width ?? 0;
  const height = size?.height ?? 0;
  // Fully open, the flat green's edge lies well beyond the screen's corners.
  const revealRadius = useDerivedValue(() => Math.max(1, Math.hypot(width, height) * 1.6 * opened.get()));

  return (
    <View style={StyleSheet.absoluteFill} onLayout={onLayout} pointerEvents="none" aria-hidden>
      {size ? (
        <Canvas style={StyleSheet.absoluteFill}>
          <Rect x={0} y={0} width={width} height={height}>
            <LinearGradient start={vec(0, 0)} end={vec(0, height)} colors={[...colors.maniGreens]} positions={POSITIONS} />
          </Rect>
          <Rect x={0} y={0} width={width} height={height}>
            <RadialGradient c={vec(width * 0.9, height * 0.05)} r={width * 0.8} colors={DEEP_GLOW} />
          </Rect>
          <Rect x={0} y={0} width={width} height={height}>
            <RadialGradient c={vec(width * 0.05, height * 0.42)} r={width * 0.75} colors={LIGHT_GLOW} />
          </Rect>
          <Rect x={0} y={0} width={width} height={height}>
            <RadialGradient c={vec(width / 2, height * 0.42)} r={revealRadius} colors={REVEAL} positions={REVEAL_STOPS} />
          </Rect>
        </Canvas>
      ) : null}
    </View>
  );
}
