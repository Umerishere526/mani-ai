// ABOUTME: The name screen's spirit backdrop in the browser: plain brand green until Skia's CanvasKit runtime has
// ABOUTME: loaded, then the spirit's light.

import { StyleSheet, View } from 'react-native';
import { SkiaWeb } from '@/components/shared/skia-web';
import { colors } from '@/lib/tokens';

const PLAIN = [StyleSheet.absoluteFill, { backgroundColor: colors.primary[900] }];

export function SpiritBackdrop() {
  return <SkiaWeb getComponent={() => import('./spirit-backdrop-canvas')} fallback={<View style={PLAIN} pointerEvents="none" />} componentProps={{}} />;
}
