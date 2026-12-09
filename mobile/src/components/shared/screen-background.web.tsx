// ABOUTME: The screen background in the browser: plain brand green until Skia's CanvasKit runtime has loaded,
// ABOUTME: then the tonal glow.

import { StyleSheet, View } from 'react-native';
import { colors } from '@/lib/tokens';
import type { GlowPosition, ScreenBackgroundProps } from './screen-background-canvas';
import { SkiaWeb } from './skia-web';

export type { GlowPosition, ScreenBackgroundProps };

const PLAIN = [StyleSheet.absoluteFill, { backgroundColor: colors.primary[900] }];

export function ScreenBackground(props: ScreenBackgroundProps) {
  return (
    <SkiaWeb
      getComponent={() => import('./screen-background-canvas')}
      fallback={<View style={PLAIN} pointerEvents="none" />}
      componentProps={props}
    />
  );
}
