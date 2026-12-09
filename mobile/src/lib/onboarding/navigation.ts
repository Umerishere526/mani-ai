// ABOUTME: Moves onboarding forward one screen: pushes the route after the current one so the back chevron
// ABOUTME: returns here. Does nothing after the last screen.

import { router } from 'expo-router';
import { nextRoute, type OnboardingRoute } from './steps';

export function pushNextRoute(route: OnboardingRoute): void {
  const next = nextRoute(route);
  if (next) router.push(next);
}
