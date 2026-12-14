// ABOUTME: The returning person's Take a Deep Breath (lookbook screens 19 and 20): Home opens it once per launch for
// ABOUTME: someone already signed in; the full ring says "Good to see you again." and leads straight on to Home.

import { router } from 'expo-router';
import en from '@/dictionaries/en.json';
import { BreathSession } from '@/components/onboarding/breath';
import { launchBreath } from '@/lib/home/launch-breath';

export default function BreatheScreen() {
  const toHome = () => {
    launchBreath.finishLaunchBreath();
    router.replace('/');
  };

  return <BreathSession route="/breathe" closingLine={en.onboarding.breath.returnLine} onDone={toHome} />;
}
