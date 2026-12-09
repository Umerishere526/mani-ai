// ABOUTME: Where Verify Your Age sends a person: under 18 to the We Care stop, everyone else on to Terms &
// ABOUTME: Privacy. Kept apart from the screen so the rule has a test of its own.

import type { AgeBracket } from '@/types/onboarding';
import type { OnboardingRoute } from './steps';

export const AGE_BRACKETS: readonly AgeBracket[] = ['under18', '18-24', '25-34', '35-44', '45-54', '55-64', '65+'];

export function routeAfterAge(bracket: AgeBracket): OnboardingRoute {
  return bracket === 'under18' ? '/(onboarding)/we-care' : '/(onboarding)/terms';
}
