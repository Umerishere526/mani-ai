// ABOUTME: The Meet mani heading, "Meet" in the heading serif followed by Manasa's Roca Two logo with its trademark sign,
// ABOUTME: and the tagline, "Emotional Support" over "Made Simple", centred beneath in the lookbook's body face.

import { View } from 'react-native';
import en from '@/dictionaries/en.json';
import { BodyText } from '../body-text';
import { LogoHeading } from '../logo-heading';

export function MeetIntro() {
  return (
    <View className="items-center">
      <LogoHeading size="hero" lead={en.onboarding.meet.titleLead} accessibilityLabel={en.onboarding.meet.title} />
      <View className="mt-3 items-center">
        <BodyText className="text-center text-[17px] leading-[25px] tracking-[1px]">{en.onboarding.meet.taglineLine1}</BodyText>
        <BodyText className="text-center text-[17px] leading-[25px] tracking-[1px]">{en.onboarding.meet.taglineLine2}</BodyText>
      </View>
    </View>
  );
}
