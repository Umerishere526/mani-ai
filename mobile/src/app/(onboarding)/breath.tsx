// ABOUTME: Take a Deep Breath, the first onboarding screen: every walk through onboarding starts here with no answers
// ABOUTME: chosen, runs the breathing ring (which can be skipped), then moves on to Meet mani once its question has been read.

import { router } from 'expo-router';
import { useEffect, useEffectEvent } from 'react';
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

  return <BreathSession route={ROUTE} onDone={advance} />;
}
