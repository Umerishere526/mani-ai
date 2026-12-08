// ABOUTME: The brand green behind every screen with the lookbook's tonal glow: a soft radial lift from the lighter
// ABOUTME: tonal green to the primary green, placed upper, central or lower to suit the screen's composition.

import { useState } from 'react';
import { StyleSheet, View, type LayoutChangeEvent } from 'react-native';
import { Canvas, Rect, RadialGradient, vec } from '@shopify/react-native-skia';
import { colors } from '@/lib/tokens';

export type GlowPosition = 'upper' | 'central' | 'lower';

export interface ScreenBackgroundProps {
  /** Where the lighter tonal area sits; central unless the screen's focus is high or low. */
  glow?: GlowPosition;
}

const GLOW_CENTRE_Y: Record<GlowPosition, number> = { upper: 0.28, central: 0.5, lower: 0.78 };
const GLOW_COLOURS = [colors.tonal, colors.support, colors.primary[900]];
const GLOW_STOPS = [0, 0.45, 1];

export default function ScreenBackground({ glow = 'central' }: ScreenBackgroundProps) {
  const [size, setSize] = useState<{ width: number; height: number } | null>(null);
  const onLayout = (event: LayoutChangeEvent) => {
    const { width, height } = event.nativeEvent.layout;
    setSize((current) => (current?.width === width && current?.height === height ? current : { width, height }));
  };

  return (
    <View style={StyleSheet.absoluteFill} onLayout={onLayout} pointerEvents="none" aria-hidden>
      {size ? (
        <Canvas style={StyleSheet.absoluteFill}>
          <Rect x={0} y={0} width={size.width} height={size.height} color={colors.primary[900]} />
          <Rect x={0} y={0} width={size.width} height={size.height}>
            <RadialGradient
              c={vec(size.width / 2, size.height * GLOW_CENTRE_Y[glow])}
              r={Math.max(size.width, size.height) * 0.7}
              colors={GLOW_COLOURS}
              positions={GLOW_STOPS}
            />
          </Rect>
        </Canvas>
      ) : null}
    </View>
  );
}
