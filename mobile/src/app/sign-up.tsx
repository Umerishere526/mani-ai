// ABOUTME: Create an account with email and password, in the onboarding frame. When the project requires email
// ABOUTME: confirmation, it says so and points to sign-in instead of signing in.

import { router } from 'expo-router';
import { useState } from 'react';
import { View } from 'react-native';
import { AuthLayout, AuthSwitchLink, CredentialsForm } from '@/components/auth';
import { BodyText, Heading, OnboardingShell } from '@/components/onboarding';
import en from '@/dictionaries/en.json';
import { useAsyncAction } from '@/hooks/useAsyncAction';
import { sessionManager } from '@/lib/api';
import { useOnboardingAnswers } from '@/providers';
import { errorMessage } from '@/lib/utils';

const ROUTE = '/sign-up';
const MIN_PASSWORD_LENGTH = 8;

export default function SignUpScreen() {
  const [confirmationSentTo, setConfirmationSentTo] = useState<string | null>(null);
  const { update } = useOnboardingAnswers();
  const signUp = useAsyncAction(async (email: string, password: string) => {
    // Before the account exists, so the answers reach this account's profile and no other that signs in here.
    update({ accountEmail: email });
    const result = await sessionManager.signUp(email, password);
    if (result === 'confirmEmail') setConfirmationSentTo(email);
  });
  const toSignIn = <AuthSwitchLink prompt={en.onboarding.account.haveAccount} linkLabel={en.auth.signInLink} onPress={() => router.replace('/sign-in')} />;

  // The confirmation stands alone, a little above the middle; the form sits in Welcome back's composition, its heading
  // on the same line, the form at the providers' width.
  if (confirmationSentTo) {
    return (
      <OnboardingShell route={ROUTE}>
        <View className="flex-1">
          <View style={{ flex: 2 }} />
          <Heading className="text-center">{en.auth.confirmEmailTitle}</Heading>
          <BodyText className="mt-6 text-center">{en.auth.confirmEmailIntro}</BodyText>
          <BodyText className="mt-2 text-center font-semibold text-pearl">{confirmationSentTo}</BodyText>
          <View className="mt-12">{toSignIn}</View>
          <View style={{ flex: 3 }} />
        </View>
      </OnboardingShell>
    );
  }

  return (
    <OnboardingShell route={ROUTE}>
      <AuthLayout title={en.onboarding.account.title} intro={en.onboarding.account.intro} footer={toSignIn}>
        <View className="w-5/6 self-center">
          <CredentialsForm
            submitLabel={en.auth.signUp}
            busyLabel={en.auth.signingUp}
            isBusy={signUp.isRunning}
            errorMessage={signUp.error ? errorMessage(signUp.error) : null}
            minPasswordLength={MIN_PASSWORD_LENGTH}
            isNewPassword
            passwordHint={en.auth.passwordHintSignUp}
            onSubmit={signUp.run}
          />
        </View>
      </AuthLayout>
    </OnboardingShell>
  );
}
