// ABOUTME: The returning person's Take a Deep Breath (lookbook screens 19 and 20): Home opens it once per launch for
// ABOUTME: someone already signed in, and it moves on to Home by itself three seconds after the ring is full.

import { router } from 'expo-router';
import { BreathSession } from '@/components/onboarding/breath';
import { launchBreath } from '@/lib/home/launch-breath';

export default function BreatheScreen() {
  const toHome = () => {
    launchBreath.finishLaunchBreath();
    router.replace('/');
  };

  return <BreathSession route="/breathe" onDone={toHome} />;
}
