// ABOUTME: A round onboarding choice sized so a row of them spans the screen (feeling and focus screens).

import { useWindowDimensions } from 'react-native';
import { optionWidth } from '@/lib/onboarding/grid';
import { SelectionOption, type SelectionOptionProps } from './selection-option';

export interface SelectionCircleProps extends Omit<SelectionOptionProps, 'className' | 'style'> {
  /** How many circles share a row. */
  columns: number;
  /** The space between options in a row. */
  gap: number;
}

export function SelectionCircle({ columns, gap, ...props }: SelectionCircleProps) {
  const { width } = useWindowDimensions();
  const diameter = optionWidth(width, columns, gap);

  return <SelectionOption {...props} className="rounded-full" style={{ width: diameter, height: diameter }} />;
}
