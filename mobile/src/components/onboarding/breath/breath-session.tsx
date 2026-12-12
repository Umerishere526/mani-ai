// ABOUTME: Take a Deep Breath in the onboarding frame: a ring fills while the person breathes, then
// ABOUTME: "How are you feeling now?" fades in above the full ring with 100% inside it, held to read, then all of it fades out.
// ABOUTME: Skip, under the ring while it fills, leaves at once.

import { useWindowDimensions, View } from 'react-native';
import Animated, { FadeIn, useAnimatedStyle } from 'react-native-reanimated';
import en from '@/dictionaries/en.json';
import { Text } from '@/components/shared';
import { useBreathingTimer } from '@/hooks/useBreathingTimer';
import { QUESTION_ARRIVE_MS } from '@/lib/onboarding/breathing';
import type { FramedRoute } from '@/lib/onboarding/steps';
import { Heading } from '../heading';
import { OnboardingShell } from '../onboarding-shell';
import { BreathingRing } from './breathing-ring';
import { SkipBreathButton } from './skip-breath-button';

const RING_OF_WIDTH = 0.8;
/** The free height's shares above and below the ring, which put its centre just above the screen's middle as the
 * lookbook draws it, leaving room above for the question. */
const SPACE = { above: 2, below: 3 } as const;
/** The question and the 100% arrive slowly, so the finished breath settles rather than snaps. */
const ARRIVE = FadeIn.duration(QUESTION_ARRIVE_MS);

export interface BreathSessionProps {
  route: FramedRoute;
  onDone: () => void;
}

export function BreathSession({ route, onDone }: BreathSessionProps) {
  const { width } = useWindowDimensions();
  const { progress, opacity, isComplete } = useBreathingTimer(onDone);
  const leaving = useAnimatedStyle(() => ({ opacity: opacity.get() }));

  return (
    <OnboardingShell route={route} canGoBack={false}>
      <Animated.View className="flex-1 items-center" style={leaving}>
        <View style={{ flex: SPACE.above }} />
        {/* The ring keeps its place when the question appears above it, so the screen does not jump. The background
            stays the flat brand green the lookbook gives this screen, the same as the ring's inner circle. */}
        <View className="relative">
          {isComplete ? (
            <Animated.View entering={ARRIVE} className="absolute inset-x-0 bottom-full items-center pb-8">
              <Heading className="text-center">{en.onboarding.breath.completeTitle}</Heading>
            </Animated.View>
          ) : null}
          <BreathingRing size={width * RING_OF_WIDTH} progress={progress}>
            {isComplete ? (
              <Animated.View entering={ARRIVE}>
                <Text className="font-body text-[34px] text-pearl">{en.onboarding.breath.complete}</Text>
              </Animated.View>
            ) : (
              <Heading className="text-center">{en.onboarding.breath.title}</Heading>
            )}
          </BreathingRing>
        </View>
        <View className="items-center" style={{ flex: SPACE.below }}>
          {isComplete ? null : (
            <View className="mt-8">
              <SkipBreathButton onPress={onDone} />
            </View>
          )}
        </View>
      </Animated.View>
    </OnboardingShell>
  );
}
