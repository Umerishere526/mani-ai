// ABOUTME: Meet mani, the second onboarding screen: the spirit breathing above the heading and the tagline, with a
// ABOUTME: Continue capsule that moves on to Verify Your Age.

import { useWindowDimensions, View } from 'react-native';
import { useSharedValue } from 'react-native-reanimated';
import en from '@/dictionaries/en.json';
import { Spirit } from '@/components/exercises';
import { CapsuleButton, Heading, OnboardingShell } from '@/components/onboarding';
import { MeetTagline } from '@/components/onboarding/meet';
import { pushNextRoute } from '@/lib/onboarding/navigation';

const ROUTE = '/(onboarding)/meet';
const SPIRIT_OF_WIDTH = 0.6;

export default function MeetScreen() {
  const { width } = useWindowDimensions();
  const voice = useSharedValue(0);

  return (
    <OnboardingShell
      glow="upper"
      route={ROUTE}
      canGoBack={false}
      footer={<CapsuleButton label={en.onboarding.continue} className="w-1/2 self-center" onPress={() => pushNextRoute(ROUTE)} />}
    >
      <View className="flex-1 items-center justify-center">
        <Spirit size={width * SPIRIT_OF_WIDTH} voice={voice} accessibilityLabel={en.onboarding.meet.spiritLabel} />
        <Heading className="mt-2 text-center">{en.onboarding.meet.title}</Heading>
        <View className="mt-1.5">
          <MeetTagline />
        </View>
      </View>
    </OnboardingShell>
  );
}
