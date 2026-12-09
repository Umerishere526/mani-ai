// ABOUTME: We Care: the stop for someone under 18. MANI is for adults, so the only way on is back to Verify
// ABOUTME: Your Age, which also forgets the bracket they chose.

import { router } from 'expo-router';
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
    <OnboardingShell route="/(onboarding)/we-care" canGoBack={false} footer={<CapsuleButton label={en.onboarding.weCare.wrongAge} className="w-3/4 self-center" onPress={wrongAge} />}>
      <Heading>{en.onboarding.weCare.title}</Heading>
      <BodyText className="mt-3">{en.onboarding.weCare.body}</BodyText>
    </OnboardingShell>
  );
}
