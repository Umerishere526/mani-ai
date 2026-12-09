// ABOUTME: The two question sets on the personal focus screen, read from the dictionary so the keys are the
// ABOUTME: values: what the person wants to achieve, then what is within their control.

import en from '@/dictionaries/en.json';
import type { SelectionGridOption } from '@/components/onboarding/selection';

export type Goal = keyof typeof en.onboarding.personalFocus.goals;
export type Control = keyof typeof en.onboarding.personalFocus.controls;

function optionsOf<T extends string>(labels: Record<T, string>): SelectionGridOption<T>[] {
  return (Object.keys(labels) as T[]).map((value) => ({ value, label: labels[value] }));
}

export const GOAL_OPTIONS = optionsOf<Goal>(en.onboarding.personalFocus.goals);
export const CONTROL_OPTIONS = optionsOf<Control>(en.onboarding.personalFocus.controls);
