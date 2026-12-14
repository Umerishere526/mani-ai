// ABOUTME: Take a Deep Breath in the onboarding frame: a ring fills while the person breathes, then one short line
// ABOUTME: fades in, centred inside the full ring in place of the title, and the screen fades out and moves on.

import { useWindowDimensions, View } from 'react-native';
import Animated, { FadeIn, useAnimatedStyle } from 'react-native-reanimated';
import en from '@/dictionaries/en.json';
import { useBreathingTimer } from '@/hooks/useBreathingTimer';
import { LINE_ARRIVE_MS } from '@/lib/onboarding/breathing';
import type { FramedRoute } from '@/lib/onboarding/steps';
import { Heading } from '../heading';
import { OnboardingShell } from '../onboarding-shell';
import { BreathingRing } from './breathing-ring';

const RING_OF_WIDTH = 0.8;
/** The free height's shares above and below the ring, which put its centre just above the screen's middle as the
 * lookbook draws it. */
const SPACE = { above: 2, below: 3 } as const;
/** The closing line arrives gently, so the finished breath settles rather than snaps. */
const ARRIVE = FadeIn.duration(LINE_ARRIVE_MS);

export interface BreathSessionProps {
  route: FramedRoute;
  /** The one line shown inside the full ring: "Let's get started." in onboarding, "Good to see you again." for
   * someone returning (Manasa, 2026-12-12). */
  closingLine: string;
  onDone: () => void;
}

export function BreathSession({ route, closingLine, onDone }: BreathSessionProps) {
  const { width } = useWindowDimensions();
  const { progress, opacity, isComplete } = useBreathingTimer(onDone);
  const leaving = useAnimatedStyle(() => ({ opacity: opacity.get() }));

  return (
    <OnboardingShell route={route} canGoBack={false}>
      <Animated.View className="flex-1 items-center" style={leaving}>
        <View style={{ flex: SPACE.above }} />
        {/* The background stays the flat brand green the lookbook gives this screen, the same as the ring's inner
            circle. */}
        <BreathingRing size={width * RING_OF_WIDTH} progress={progress}>
          {isComplete ? (
            <Animated.View entering={ARRIVE}>
              <Heading className="text-center">{closingLine}</Heading>
            </Animated.View>
          ) : (
            <Heading className="text-center">{en.onboarding.breath.title}</Heading>
          )}
        </BreathingRing>
        <View style={{ flex: SPACE.below }} />
      </Animated.View>
    </OnboardingShell>
  );
}
