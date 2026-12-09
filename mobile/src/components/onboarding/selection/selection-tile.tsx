// ABOUTME: A rounded-square onboarding choice at the width its grid gives it and the height its aspect sets, its label
// ABOUTME: a size up from the circles' (personal focus screen).

import { SelectionOption, type SelectionOptionProps } from './selection-option';

export interface SelectionTileProps extends Omit<SelectionOptionProps, 'className' | 'style'> {
  /** The width; the height follows from it. */
  size: number;
  /** The height as a share of the width. */
  aspect: number;
}

export function SelectionTile({ size, aspect, ...props }: SelectionTileProps) {
  return (
    <SelectionOption
      {...props}
      className="rounded-3xl px-2"
      labelClassName="text-[15px] leading-[22px]"
      style={{ width: size, height: size * aspect }}
    />
  );
}
