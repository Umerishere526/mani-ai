// ABOUTME: Terms & Privacy: what MANI does with a person's data and what it is not, accepted with one capsule
// ABOUTME: before the questions about them begin.

import { View } from 'react-native';
import { BodyText, CapsuleButton, Heading, OnboardingShell } from '@/components/onboarding';
import { TermsAgreement } from '@/components/onboarding/terms';
import en from '@/dictionaries/en.json';
import { pushNextRoute } from '@/lib/onboarding/navigation';
import { useOnboardingAnswers } from '@/providers';

const ROUTE = '/(onboarding)/terms';

export default function TermsScreen() {
  const { update } = useOnboardingAnswers();

  const accept = () => {
    update({ acceptedTerms: true });
    pushNextRoute(ROUTE);
  };

  return (
    <OnboardingShell
      route={ROUTE}
      footer={
        <View>
          <CapsuleButton label={en.onboarding.terms.accept} className="w-3/4 self-center" onPress={accept} />
          <TermsAgreement className="mt-4" />
        </View>
      }
    >
      <Heading bold>{en.onboarding.terms.title}</Heading>
      <Heading level={2} className="mt-8">
        {en.onboarding.terms.dataTitle}
      </Heading>
      <BodyText className="mt-2">{en.onboarding.terms.dataBody}</BodyText>
      <Heading level={2} className="mt-6">
        {en.onboarding.terms.knowTitle}
      </Heading>
      <BodyText className="mt-2">{en.onboarding.terms.knowBody}</BodyText>
    </OnboardingShell>
  );
}
