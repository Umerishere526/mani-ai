// ABOUTME: MANI's spirit in the browser: loads Skia's CanvasKit runtime before drawing, with an empty square of
// ABOUTME: the same size until it is ready.

import { View } from 'react-native';
import { SkiaWeb } from '@/components/shared/skia-web';
import type { SpiritProps } from './spirit-canvas';

export type { SpiritProps };

export function Spirit(props: SpiritProps) {
  return (
    <SkiaWeb
      getComponent={() => import('./spirit-canvas')}
      fallback={<View style={{ width: props.size, height: props.size }} />}
      componentProps={props}
    />
  );
}
