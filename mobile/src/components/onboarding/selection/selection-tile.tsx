// ABOUTME: A rounded-square onboarding choice at the width its grid gives it, a little shorter than wide (personal
// ABOUTME: focus screen).

import { TILE_ASPECT } from '@/lib/onboarding/grid';
import { SelectionOption, type SelectionOptionProps } from './selection-option';

export interface SelectionTileProps extends Omit<SelectionOptionProps, 'className' | 'style'> {
  /** The width; the height follows from it. */
  size: number;
}

export function SelectionTile({ size, ...props }: SelectionTileProps) {
  return <SelectionOption {...props} className="rounded-3xl px-5" style={{ width: size, height: size * TILE_ASPECT }} />;
}
