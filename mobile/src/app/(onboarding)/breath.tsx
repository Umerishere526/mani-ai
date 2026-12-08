// ABOUTME: Take a Deep Breath, the first onboarding screen: the one-minute breathing ring, then on to Meet mani by
// ABOUTME: itself three seconds after it is full.

import { router } from 'expo-router';
import { BreathSession } from '@/components/onboarding/breath';
import { nextRoute } from '@/lib/onboarding/steps';

const ROUTE = '/(onboarding)/breath';

export default function BreathScreen() {
  const advance = () => {
    const next = nextRoute(ROUTE);
    if (next) router.replace(next);
  };

  return <BreathSession route={ROUTE} onDone={advance} />;
}
