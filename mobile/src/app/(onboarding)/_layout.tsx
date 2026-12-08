// ABOUTME: The onboarding sequence's own stack: screens slide in from the right over the brand green, except Meet mani,
// ABOUTME: which fades in slowly after the breath; no native header, since each screen draws its own top bar.

import { Stack } from 'expo-router';
import { colors } from '@/lib/tokens';

const SCREEN = { headerShown: false, animation: 'slide_from_right', contentStyle: { backgroundColor: colors.primary[900] } } as const;
// The breath hands over to Meet mani by itself, so the change should feel like the same calm moment going on.
const AFTER_BREATH = { animation: 'fade', animationDuration: 900 } as const;

export default function OnboardingLayout() {
  return (
    <Stack screenOptions={SCREEN}>
      <Stack.Screen name="meet" options={AFTER_BREATH} />
    </Stack>
  );
}
