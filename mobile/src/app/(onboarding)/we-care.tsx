// ABOUTME: We Care: the stop for someone under 18. MANI is for adults, so the only way on is back to Verify
// ABOUTME: Your Age, which also forgets the bracket they chose.

import { router } from 'expo-router';
import { View } from 'react-native';
import { BodyText, CapsuleButton, Heading, OnboardingShell } from '@/components/onboarding';
import en from '@/dictionaries/en.json';
import { useOnboardingAnswers } from '@/providers';

export default function WeCareScreen() {
  const { update } = useOnboardingAnswers();

  const wrongAge = () => {
    update({ ageBracket: null });
    router.back();
  };

  return (
    <OnboardingShell route="/(onboarding)/we-care" canGoBack={false}>
      <View className="flex-1">
        <View style={{ flex: 2 }} />
        <Heading>{en.onboarding.weCare.title}</Heading>
        <BodyText className="mt-12 text-[18px] leading-[26px]">{en.onboarding.weCare.body}</BodyText>
        <View style={{ flex: 11 }} />
        <CapsuleButton label={en.onboarding.weCare.wrongAge} className="w-5/6 self-center" onPress={wrongAge} />
        <View style={{ flex: 2 }} />
      </View>
    </OnboardingShell>
  );
}
