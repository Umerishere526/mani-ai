// ABOUTME: A rounded-square onboarding choice sized so a row of them spans the screen (personal focus screen).

import { useWindowDimensions } from 'react-native';
import { optionWidth } from '@/lib/onboarding/grid';
import { SelectionOption, type SelectionOptionProps } from './selection-option';

export interface SelectionTileProps extends Omit<SelectionOptionProps, 'className' | 'style'> {
  /** How many tiles share a row. */
  columns: number;
}

export function SelectionTile({ columns, ...props }: SelectionTileProps) {
  const { width } = useWindowDimensions();
  const side = optionWidth(width, columns);

  return <SelectionOption {...props} className="rounded-3xl px-5" style={{ width: side, height: side * 0.72 }} />;
}
