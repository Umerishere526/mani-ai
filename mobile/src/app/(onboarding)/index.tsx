// ABOUTME: The onboarding group's entry: a signed-out person starts at the breathing screen; someone signed in
// ABOUTME: whose profile still has no style skips the opening and age screens and starts at their name.

import { Redirect } from 'expo-router';
import { useSession } from '@/hooks/useSession';

export default function OnboardingIndex() {
  const { status } = useSession();
  return <Redirect href={status === 'signedIn' ? '/(onboarding)/name' : '/(onboarding)/breath'} />;
}
