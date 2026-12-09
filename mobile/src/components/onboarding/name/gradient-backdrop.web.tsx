// ABOUTME: The name screen's gradient in the browser: plain brand green until Skia's CanvasKit runtime has
// ABOUTME: loaded, then the gradient.

import { StyleSheet, View } from 'react-native';
import { SkiaWeb } from '@/components/shared/skia-web';
import { colors } from '@/lib/tokens';

const PLAIN = [StyleSheet.absoluteFill, { backgroundColor: colors.primary[900] }];

export function GradientBackdrop() {
  return <SkiaWeb getComponent={() => import('./gradient-backdrop-canvas')} fallback={<View style={PLAIN} pointerEvents="none" />} componentProps={{}} />;
}
