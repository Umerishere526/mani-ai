// ABOUTME: The Meet mani tagline, "Emotional Support" over "Made Simple™", centred under the heading in the
// ABOUTME: lookbook's body face.

import { View } from 'react-native';
import en from '@/dictionaries/en.json';
import { BodyText } from '@/components/onboarding';

export function MeetTagline() {
  return (
    <View className="items-center">
      <BodyText className="text-center">{en.onboarding.meet.taglineLine1}</BodyText>
      <BodyText className="text-center">{en.onboarding.meet.taglineLine2}</BodyText>
    </View>
  );
}
