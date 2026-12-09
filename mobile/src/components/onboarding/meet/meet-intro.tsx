// ABOUTME: The Meet mani heading, with the trademark sign small and raised after "mani" as the wordmark wears it, and the
// ABOUTME: tagline, "Emotional Support" over "Made Simple", centred beneath in the lookbook's body face.

import { View } from 'react-native';
import en from '@/dictionaries/en.json';
import { Text } from '@/components/shared';
import { BodyText } from '../body-text';
import { Heading } from '../heading';

export function MeetIntro() {
  return (
    <View className="items-center">
      {/* The splash's title is its hero line, larger than a screen heading, as the lookbook draws it. */}
      <View className="flex-row items-start">
        <Heading className="text-[34px] leading-[42px]">{en.onboarding.meet.title}</Heading>
        <Text aria-hidden className="ml-[1px] mt-[6px] font-body text-[9px] leading-[10px] text-pearl">{en.onboarding.trademark}</Text>
      </View>
      <View className="mt-3 items-center">
        <BodyText className="text-center text-[17px] leading-[26px] tracking-[1px]">{en.onboarding.meet.taglineLine1}</BodyText>
        <BodyText className="text-center text-[17px] leading-[26px] tracking-[1px]">{en.onboarding.meet.taglineLine2}</BodyText>
      </View>
    </View>
  );
}
