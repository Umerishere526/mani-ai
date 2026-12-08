// ABOUTME: Take a Deep Breath in the onboarding frame: a ring fills over one minute while the person breathes, then it
// ABOUTME: fades in how they feel and the full percentage, and calls `onDone` three seconds later.

import { useWindowDimensions, View } from 'react-native';
import Animated, { FadeIn } from 'react-native-reanimated';
import en from '@/dictionaries/en.json';
import { Text } from '@/components/shared';
import { useBreathingTimer } from '@/hooks/useBreathingTimer';
import { BREATH_DURATION_MS, percentAt } from '@/lib/onboarding/breathing';
import type { FramedRoute } from '@/lib/onboarding/steps';
import { fillTemplate } from '@/lib/utils';
import { Heading } from '../heading';
import { OnboardingShell } from '../onboarding-shell';
import { BreathingRing } from './breathing-ring';

const RING_OF_WIDTH = 0.8;
/** The question and the percentage arrive slowly, so the finished breath settles rather than snaps. */
const ARRIVE = FadeIn.duration(1200);

export interface BreathSessionProps {
  route: FramedRoute;
  onDone: () => void;
}

export function BreathSession({ route, onDone }: BreathSessionProps) {
  const { width } = useWindowDimensions();
  const { progress, isComplete } = useBreathingTimer(onDone);
  const percent = fillTemplate(en.onboarding.breath.percent, { percent: String(percentAt(BREATH_DURATION_MS)) });

  return (
    <OnboardingShell route={route} canGoBack={false} glow={null}>
      <View className="flex-1 items-center justify-center">
        {/* The ring keeps its place when the question appears above it, so the screen does not jump. The background
            stays the flat brand green the lookbook gives this screen, the same as the ring's inner circle. */}
        <View className="relative">
          {isComplete ? (
            <Animated.View entering={ARRIVE} className="absolute inset-x-0 bottom-full items-center pb-12">
              <Heading className="text-center">{en.onboarding.breath.completeTitle}</Heading>
            </Animated.View>
          ) : null}
          <BreathingRing size={width * RING_OF_WIDTH} progress={progress}>
            {isComplete ? (
              <Animated.View entering={ARRIVE}>
                <Text className="font-body text-[40px] text-pearl">{percent}</Text>
              </Animated.View>
            ) : (
              <Heading className="text-center">{en.onboarding.breath.title}</Heading>
            )}
          </BreathingRing>
        </View>
      </View>
    </OnboardingShell>
  );
}
