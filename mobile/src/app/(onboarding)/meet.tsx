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
  const spiritSize = width * SPIRIT_OF_WIDTH;

  return (
    <OnboardingShell
      glow="upper"
      route={ROUTE}
      canGoBack={false}
      footer={<CapsuleButton label={en.onboarding.continue} className="w-1/2 self-center" onPress={() => pushNextRoute(ROUTE)} />}
    >
      {/* The heading and tagline sit at the screen's middle and the spirit in the space above them, as the lookbook's
          splash places them. */}
      <View className="flex-1 items-center">
        <View className="flex-1 justify-center" style={{ minHeight: spiritSize }}>
          <Spirit size={spiritSize} voice={voice} accessibilityLabel={en.onboarding.meet.spiritLabel} />
        </View>
        <Heading className="text-center">{en.onboarding.meet.title}</Heading>
        <View className="mt-1.5 flex-1">
          <MeetTagline />
        </View>
      </View>
    </OnboardingShell>
  );
}
