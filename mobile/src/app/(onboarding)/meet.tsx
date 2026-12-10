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
/** Where the spirit's centre, the heading's top and Continue's top sit, as shares of the screen's height, so every
 * phone height keeps its proportions: the lookbook's splash, with the spirit and text a little lower and Continue a
 * little higher to close the gap between them, as Manasa asked on the review call. */
const SPIRIT_CENTRE = '23%';
const HEADING_TOP = '45%';
const CONTINUE_TOP = '82%';

export default function MeetScreen() {
  const { width } = useWindowDimensions();
  const spiritSize = width * SPIRIT_OF_WIDTH;

  // The lookbook's splash has no wordmark, back chevron or progress bar, so it is drawn without the onboarding top bar.
  return (
    <OnboardingShell route={ROUTE} canGoBack={false} topBar={false} fit>
      <View className="flex-1">
        <View className="absolute inset-x-0 items-center" style={{ top: SPIRIT_CENTRE, marginTop: -spiritSize / 2 }}>
          <Spirit size={spiritSize} accessibilityLabel={en.onboarding.meet.spiritLabel} />
        </View>
        <View className="absolute inset-x-0 items-center" style={{ top: HEADING_TOP }}>
          <MeetIntro />
        </View>
        <View className="absolute inset-x-0 items-center" style={{ top: CONTINUE_TOP }}>
          <CapsuleButton label={en.onboarding.continue} className="w-1/2" onPress={() => pushNextRoute(ROUTE)} />
        </View>
      </View>
    </OnboardingShell>
  );
}
