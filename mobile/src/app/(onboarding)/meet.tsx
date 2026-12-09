// ABOUTME: Meet mani, the second onboarding screen: the spirit breathing in the upper part of the screen, the heading
// ABOUTME: and tagline below it, and a Continue capsule low on the screen that moves on to Verify Your Age.

import { useWindowDimensions, View } from 'react-native';
import en from '@/dictionaries/en.json';
import { Spirit } from '@/components/exercises';
import { CapsuleButton, OnboardingShell } from '@/components/onboarding';
import { MeetIntro } from '@/components/onboarding/meet';
import { pushNextRoute } from '@/lib/onboarding/navigation';

const ROUTE = '/(onboarding)/meet';
const SPIRIT_OF_WIDTH = 0.6;
/** The free height's shares above the spirit, between the tagline and Continue, and below Continue, measured from the
 * lookbook's splash. */
const SPACE = { top: 2, middle: 15, bottom: 2 } as const;

export default function MeetScreen() {
  const { width } = useWindowDimensions();

  // The lookbook's splash has no wordmark, back chevron or progress bar, so it is drawn without the onboarding top bar.
  // The spacers keep its proportions: the spirit in the upper fifth, the heading just above the middle, a wide gap,
  // then Continue in the lowest eighth.
  return (
    <OnboardingShell route={ROUTE} canGoBack={false} topBar={false} fit>
      <View className="flex-1 items-center">
        <View style={{ flex: SPACE.top }} />
        <Spirit size={width * SPIRIT_OF_WIDTH} accessibilityLabel={en.onboarding.meet.spiritLabel} />
        <View className="mt-8">
          <MeetIntro />
        </View>
        <View style={{ flex: SPACE.middle }} />
        <CapsuleButton label={en.onboarding.continue} className="w-1/2" onPress={() => pushNextRoute(ROUTE)} />
        <View style={{ flex: SPACE.bottom }} />
      </View>
    </OnboardingShell>
  );
}
