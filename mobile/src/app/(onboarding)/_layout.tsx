// ABOUTME: The onboarding sequence's own stack: screens slide in from the right over the brand green, with
// ABOUTME: no native header, since each screen draws the wordmark and progress bar itself.

import { Stack } from 'expo-router';
import { colors } from '@/lib/tokens';

export default function OnboardingLayout() {
  return <Stack screenOptions={{ headerShown: false, animation: 'slide_from_right', contentStyle: { backgroundColor: colors.primary[900] } }} />;
}
