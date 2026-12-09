// ABOUTME: The onboarding sequence's own stack: screens slide in from the right over the brand green, except Meet mani and
// ABOUTME: the name screen, which fade in so the moment carries on; no native header, each screen draws its own top bar.

import { Stack } from 'expo-router';
import { colors } from '@/lib/tokens';

const SCREEN = { headerShown: false, animation: 'slide_from_right', contentStyle: { backgroundColor: colors.primary[900] } } as const;
// The breath hands over to Meet mani by itself, and the flat green opens into the name screen's gradient: both should
// feel like the same calm moment going on rather than a new page sliding over.
const FADE_IN = { animation: 'fade', animationDuration: 900 } as const;
// The breath's question cross-fades slowly into Meet mani, so the hand-over is as calm as the minute before it.
const SLOW_FADE_IN = { animation: 'fade', animationDuration: 1800 } as const;

export default function OnboardingLayout() {
  return (
    <Stack screenOptions={SCREEN}>
      <Stack.Screen name="meet" options={SLOW_FADE_IN} />
      <Stack.Screen name="name" options={FADE_IN} />
    </Stack>
  );
}
