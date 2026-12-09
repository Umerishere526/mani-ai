// ABOUTME: The breathing ring in the browser: loads Skia's CanvasKit runtime before drawing, with an empty
// ABOUTME: square of the same size until it is ready.

import { View } from 'react-native';
import { SkiaWeb } from '@/components/shared/skia-web';
import type { BreathingRingProps } from './breathing-ring-canvas';

export type { BreathingRingProps };

export function BreathingRing(props: BreathingRingProps) {
  return (
    <SkiaWeb
      getComponent={() => import('./breathing-ring-canvas')}
      fallback={<View style={{ width: props.size, height: props.size }} />}
      componentProps={props}
    />
  );
}
