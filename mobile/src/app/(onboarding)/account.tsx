// ABOUTME: Create an Account, the last onboarding screen: sign up or log in, after which the answers are sent to
// ABOUTME: the profile. Someone already signed in sends them straight from here with one Continue.

import { router } from 'expo-router';
import { View } from 'react-native';
import { BodyText, CapsuleButton, Heading, OnboardingShell } from '@/components/onboarding';
import { ProviderOptions } from '@/components/onboarding/account';
import { TermsAgreement } from '@/components/onboarding/terms';
import en from '@/dictionaries/en.json';
import { useAsyncAction } from '@/hooks/useAsyncAction';
import { useSession } from '@/hooks/useSession';
import { useOnboarding } from '@/providers';

const ROUTE = '/(onboarding)/account';

export default function AccountScreen() {
  const { status } = useSession();
  const { submitAnswers } = useOnboarding();
  const submit = useAsyncAction(submitAnswers);

  if (status === 'signedIn') {
    return (
      <OnboardingShell route={ROUTE} footer={<CapsuleButton label={en.onboarding.continue} disabled={submit.isRunning} onPress={submit.run} />}>
        <Heading className="mt-6 text-center">{en.onboarding.account.title}</Heading>
      </OnboardingShell>
    );
  }

  return (
    <OnboardingShell route={ROUTE} footer={<TermsAgreement middle={en.onboarding.account.agreeMiddle} />}>
      <Heading className="mt-6 text-center">{en.onboarding.account.title}</Heading>
      <View className="mt-10">
        <ProviderOptions providers={['apple', 'google', 'facebook']} onEmail={() => router.push('/sign-up')} />
      </View>
      <View className="mt-12 items-center gap-3">
        <BodyText>{en.onboarding.account.haveAccount}</BodyText>
        <CapsuleButton className="w-3/5" label={en.onboarding.account.logIn} onPress={() => router.push('/sign-in')} />
      </View>
    </OnboardingShell>
  );
}
