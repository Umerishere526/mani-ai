// ABOUTME: Take a Deep Breath, the first onboarding screen: a ring fills over one minute while the person breathes,
// ABOUTME: then asks how they feel, shows the full percentage and moves on to Meet mani by itself three seconds later.

import { router } from 'expo-router';
import { useWindowDimensions, View } from 'react-native';
import en from '@/dictionaries/en.json';
import { Heading, OnboardingShell } from '@/components/onboarding';
import { BreathingRing } from '@/components/onboarding/breath';
import { Text } from '@/components/shared';
import { useBreathingTimer } from '@/hooks/useBreathingTimer';
import { BREATH_DURATION_MS, percentAt } from '@/lib/onboarding/breathing';
import { nextRoute } from '@/lib/onboarding/steps';
import { fillTemplate } from '@/lib/utils';

const ROUTE = '/(onboarding)/breath';
const RING_OF_WIDTH = 0.8;

export default function BreathScreen() {
  const { width } = useWindowDimensions();
  const advance = () => {
    const next = nextRoute(ROUTE);
    if (next) router.replace(next);
  };
  const { progress, isComplete } = useBreathingTimer(advance);
  const percent = fillTemplate(en.onboarding.breath.percent, { percent: String(percentAt(BREATH_DURATION_MS)) });

  return (
    <OnboardingShell route={ROUTE} canGoBack={false}>
      <View className="flex-1 items-center justify-center">
        {/* The ring keeps its place when the question appears above it, so the screen does not jump. */}
        <View className="relative">
          {isComplete ? (
            <View className="absolute inset-x-0 bottom-full items-center pb-6">
              <Heading className="text-center">{en.onboarding.breath.completeTitle}</Heading>
            </View>
          ) : null}
          <BreathingRing size={width * RING_OF_WIDTH} progress={progress}>
            {isComplete ? (
              <Text className="font-body text-[40px] text-pearl">{percent}</Text>
            ) : (
              <Heading className="text-center">{en.onboarding.breath.title}</Heading>
            )}
          </BreathingRing>
        </View>
      </View>
    </OnboardingShell>
  );
}
