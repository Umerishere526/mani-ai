// ABOUTME: The brand green behind every screen with the lookbook's tonal glow: the lighter tonal green at the screen's
// ABOUTME: focus, falling through the supporting and primary greens to the deep green, placed upper, central or lower.

import { useState } from 'react';
import { StyleSheet, View, type LayoutChangeEvent } from 'react-native';
import { Canvas, Rect, RadialGradient, vec } from '@shopify/react-native-skia';
import { colors } from '@/lib/tokens';

export type GlowPosition = 'upper' | 'central' | 'lower';

export interface ScreenBackgroundProps {
  /** Where the lighter tonal area sits; central unless the screen's focus is high or low. Null leaves the brand green flat. */
  glow?: GlowPosition | null;
}

// Measured from the lookbook's three gradient screens (01 Product Design Direction, Backgrounds and Gradients): the
// glow's centre as a share of the height, the tonal family from the centre out, reaching the primary green at the
// screen's side edges and the deep green at the far end, so the glow is twice as tall as it is wide.
const GLOW_CENTRE_Y: Record<GlowPosition, number> = { upper: 0.12, central: 0.48, lower: 0.87 };
const GLOW_COLOURS = [colors.tonal, colors.support, colors.primary[900], colors.deep];
const GLOW_STOPS = [0, 0.4, 0.62, 1];
const GLOW_RADIUS_OF_WIDTH = 0.85;
const GLOW_STRETCH = [{ scaleY: 2 }];

export default function ScreenBackground({ glow = 'central' }: ScreenBackgroundProps) {
  const [size, setSize] = useState<{ width: number; height: number } | null>(null);
  const onLayout = (event: LayoutChangeEvent) => {
    const { width, height } = event.nativeEvent.layout;
    setSize((current) => (current?.width === width && current?.height === height ? current : { width, height }));
  };
  const centre = size && glow ? vec(size.width / 2, size.height * GLOW_CENTRE_Y[glow]) : null;

  return (
    <View style={StyleSheet.absoluteFill} onLayout={onLayout} pointerEvents="none" aria-hidden>
      {size ? (
        <Canvas style={StyleSheet.absoluteFill}>
          <Rect x={0} y={0} width={size.width} height={size.height} color={colors.primary[900]}>
            {centre ? (
              <RadialGradient
                c={centre}
                r={size.width * GLOW_RADIUS_OF_WIDTH}
                colors={GLOW_COLOURS}
                positions={GLOW_STOPS}
                transform={GLOW_STRETCH}
                origin={centre}
              />
            ) : null}
          </Rect>
        </Canvas>
      ) : null}
    </View>
  );
}
