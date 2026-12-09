// ABOUTME: The onboarding group's entry: someone new starts at the breathing screen, a signed-out person whose account has
// ABOUTME: signed in on this device before starts at Welcome back, and someone signed in without a style starts at their name.

import { Redirect } from 'expo-router';
import { useSession } from '@/hooks/useSession';

export default function OnboardingIndex() {
  const state = useSession();
  if (state.status === 'signedIn') return <Redirect href="/(onboarding)/name" />;
  return <Redirect href={state.status === 'signedOut' && state.returning ? '/sign-in' : '/(onboarding)/breath'} />;
}
