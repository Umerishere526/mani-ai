// ABOUTME: Take a Deep Breath in the onboarding frame: a ring fills over one minute while the person breathes, then
// ABOUTME: "How are you feeling now?" and Begin fade in; Begin moves on at once, or it happens three seconds later.

import { Pressable, useWindowDimensions, View } from 'react-native';
import Animated, { FadeIn } from 'react-native-reanimated';
import en from '@/dictionaries/en.json';
import { Text } from '@/components/shared';
import { useBreathingTimer } from '@/hooks/useBreathingTimer';
import type { FramedRoute } from '@/lib/onboarding/steps';
import { Heading } from '../heading';
import { OnboardingShell } from '../onboarding-shell';
import { BreathingRing } from './breathing-ring';

const RING_OF_WIDTH = 0.8;
/** The question and Begin arrive slowly, so the finished breath settles rather than snaps. */
const ARRIVE = FadeIn.duration(1200);

export interface BreathSessionProps {
  route: FramedRoute;
  onDone: () => void;
}

export function BreathSession({ route, onDone }: BreathSessionProps) {
  const { width } = useWindowDimensions();
  const { progress, isComplete } = useBreathingTimer(onDone);

  return (
    <OnboardingShell route={route} canGoBack={false}>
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
                <Pressable onPress={onDone} hitSlop={16} accessibilityRole="button" accessibilityLabel={en.onboarding.breath.begin}>
                  <Text className="font-serif text-[28px] text-pearl">{en.onboarding.breath.begin}</Text>
                </Pressable>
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
