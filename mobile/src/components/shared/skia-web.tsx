// ABOUTME: Loads Skia's CanvasKit runtime in the browser before drawing a Skia component, showing a fallback until
// ABOUTME: it is ready; during static rendering on the server there is no browser, so only the fallback renders.

import type { ComponentType, ReactElement } from 'react';
import { WithSkiaWeb } from '@shopify/react-native-skia/lib/module/web';

// public/canvaskit.wasm, copied there by setup-skia-web on install.
const OPTIONS = { locateFile: (file: string) => `/${file}` };

export interface SkiaWebProps<P extends object> {
  getComponent: () => Promise<{ default: ComponentType<P> }>;
  fallback: ReactElement;
  componentProps: P;
}

export function SkiaWeb<P extends object>({ getComponent, fallback, componentProps }: SkiaWebProps<P>) {
  if (typeof document === 'undefined') return fallback;
  return <WithSkiaWeb getComponent={getComponent} fallback={fallback} opts={OPTIONS} componentProps={componentProps} />;
}
