// ABOUTME: An exercise type's dot formation in the browser: loads Skia's CanvasKit runtime before drawing, with an
// ABOUTME: empty square of the same size until it is ready.

import { View } from 'react-native';
import { SkiaWeb } from '@/components/shared/skia-web';
import type { DotFormationProps } from './dot-formation-canvas';

export type { DotFormationProps };
export type { FormationType } from '@/lib/dot-formations';

export function DotFormation(props: DotFormationProps) {
  return (
    <SkiaWeb
      getComponent={() => import('./dot-formation-canvas')}
      fallback={<View style={{ width: props.size, height: props.size }} />}
      componentProps={props}
    />
  );
}
