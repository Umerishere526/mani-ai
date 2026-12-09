// ABOUTME: A round onboarding choice at the diameter its grid gives it (feeling and focus screens).

import { SelectionOption, type SelectionOptionProps } from './selection-option';

export interface SelectionCircleProps extends Omit<SelectionOptionProps, 'className' | 'style'> {
  /** The diameter. */
  size: number;
}

export function SelectionCircle({ size, ...props }: SelectionCircleProps) {
  return <SelectionOption {...props} className="rounded-full" style={{ width: size, height: size }} />;
}
