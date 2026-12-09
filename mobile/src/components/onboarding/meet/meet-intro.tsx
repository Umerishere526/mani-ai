// ABOUTME: The Meet mani heading, "Meet" in the heading serif followed by Manasa's Roca Two logo with its trademark sign,
// ABOUTME: and the tagline, "Emotional Support" over "Made Simple", centred beneath in the lookbook's body face.

import { View } from 'react-native';
import en from '@/dictionaries/en.json';
import { ManiLogo } from '@/components/shared';
import { BodyText } from '../body-text';
import { Heading } from '../heading';

// Its lowercase letters a little shorter than the heading's, so the heavier Roca Two sits level with "Meet".
const TITLE_LOGO_HEIGHT = 34;

export function MeetIntro() {
  return (
    <View className="items-center">
      {/* The splash's title is its hero line, larger than a screen heading, as the lookbook draws it. */}
      <View className="flex-row items-baseline gap-2.5" accessible accessibilityRole="header" accessibilityLabel={en.onboarding.meet.title}>
        <Heading accessibilityRole="text" className="text-[34px] leading-[42px]">{en.onboarding.meet.titleLead}</Heading>
        <ManiLogo height={TITLE_LOGO_HEIGHT} />
      </View>
      <View className="mt-3 items-center">
        <BodyText className="text-center text-[17px] leading-[26px] tracking-[1px]">{en.onboarding.meet.taglineLine1}</BodyText>
        <BodyText className="text-center text-[17px] leading-[26px] tracking-[1px]">{en.onboarding.meet.taglineLine2}</BodyText>
      </View>
    </View>
  );
}
