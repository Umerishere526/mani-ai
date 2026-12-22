// ABOUTME: Terms & Privacy: what MANI does with a person's data and what it is not, accepted with one capsule
// ABOUTME: before the questions about them begin.

import { View } from 'react-native';
import { BodyText, CapsuleButton, Heading, HeadingLine, LogoHeading, OnboardingShell } from '@/components/onboarding';
import { TermsAgreement } from '@/components/onboarding/terms';
import en from '@/dictionaries/en.json';
import { useDocuments } from '@/hooks/useDocuments';
import { pushNextRoute } from '@/lib/onboarding/navigation';
import { useOnboardingAnswers } from '@/providers';

const ROUTE = '/(onboarding)/terms';

export default function TermsScreen() {
  const { update } = useOnboardingAnswers();
  const documents = useDocuments();

  const accept = () => {
    update({
      acceptedTerms: true,
      acceptedDocuments: documents.map(({ document, version }) => ({ document, version })),
    });
    pushNextRoute(ROUTE);
  };

  return (
    <OnboardingShell route={ROUTE}>
      <View className="flex-1">
        <HeadingLine />
        <Heading bold>
          {en.onboarding.terms.title}
        </Heading>
        <Heading level={2} className="mt-12">
          {en.onboarding.terms.dataTitle}
        </Heading>
        <BodyText className="mt-2">{en.onboarding.terms.dataBody}</BodyText>
        <LogoHeading
          size="section"
          lead={en.onboarding.terms.knowTitleLead}
          accessibilityLabel={en.onboarding.terms.knowTitle}
          className="mt-12"
        />
        <BodyText className="mt-2">{en.onboarding.terms.knowBody}</BodyText>
        <View style={{ flex: 3, minHeight: 48 }} />
        <CapsuleButton label={en.onboarding.terms.accept} className="w-4/5 self-center" onPress={accept} />
        <TermsAgreement className="mt-5 w-4/5 self-center" />
        <View style={{ flex: 1 }} />
      </View>
    </OnboardingShell>
  );
}
