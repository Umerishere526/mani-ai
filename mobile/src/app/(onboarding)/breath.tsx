// ABOUTME: Take a Deep Breath, the first onboarding screen: every walk through onboarding starts here with no answers
// ABOUTME: chosen, runs the breathing ring, and the full ring says "Let's get started." and leads straight on to Meet mani.

import { router } from 'expo-router';
import { useEffect, useEffectEvent } from 'react';
import en from '@/dictionaries/en.json';
import { BreathSession } from '@/components/onboarding/breath';
import { nextRoute } from '@/lib/onboarding/steps';
import { useOnboardingAnswers } from '@/providers';

const ROUTE = '/(onboarding)/breath';

// Defined once, so a re-render of the screen never restarts the breathing timer's hold.
function advance() {
  const next = nextRoute(ROUTE);
  if (next) router.replace(next);
}

export default function BreathScreen() {
  const { isLoaded, clear } = useOnboardingAnswers();
  // Waits for the stored answers to be read, or they would arrive after the clear and refill the screens.
  const startOver = useEffectEvent(clear);
  useEffect(() => {
    if (isLoaded) startOver();
  }, [isLoaded]);

  return <BreathSession route={ROUTE} closingLine={en.onboarding.breath.startLine} onDone={advance} />;
}
