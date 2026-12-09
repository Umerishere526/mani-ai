// ABOUTME: Welcome back: sign in through a provider capsule or the email form it reveals, in Create an Account's
// ABOUTME: frame. The route guard moves a signed-in person on, so this screen never navigates itself after sign-in.

import { router } from 'expo-router';
import { useState } from 'react';
import { View } from 'react-native';
import { AuthSwitchLink, CredentialsForm } from '@/components/auth';
import { Heading, OnboardingShell } from '@/components/onboarding';
import { ProviderOptions } from '@/components/onboarding/account';
import en from '@/dictionaries/en.json';
import { useAsyncAction } from '@/hooks/useAsyncAction';
import { sessionManager } from '@/lib/api';
import { errorMessage } from '@/lib/utils';

const ROUTE = '/sign-in';

/** Create an Account is where this screen is opened from; a deep link has nothing beneath, so it is opened afresh. */
function goToAccount() {
  if (router.canGoBack()) router.back();
  else router.replace('/(onboarding)/account');
}

export default function SignInScreen() {
  const [isEmailOpen, setIsEmailOpen] = useState(false);
  const signIn = useAsyncAction((email: string, password: string) => sessionManager.signIn(email, password));

  return (
    <OnboardingShell route={ROUTE} onBack={goToAccount}>
      <Heading className="mt-6 text-center">{en.auth.signInTitle}</Heading>
      <View className="mt-10">
        <ProviderOptions providers={['apple', 'google']} isEmailOpen={isEmailOpen} onEmail={() => setIsEmailOpen(true)} />
      </View>
      {isEmailOpen ? (
        <View className="mt-8">
          <CredentialsForm
            submitLabel={en.auth.signIn}
            busyLabel={en.auth.signingIn}
            isBusy={signIn.isRunning}
            errorMessage={signIn.error ? errorMessage(signIn.error) : null}
            minPasswordLength={1}
            isNewPassword={false}
            passwordHint={en.auth.passwordHintSignIn}
            onSubmit={signIn.run}
          />
        </View>
      ) : null}
      <View className="mt-12">
        <AuthSwitchLink prompt={en.auth.noAccount} linkLabel={en.auth.signUpLink} onPress={goToAccount} />
      </View>
    </OnboardingShell>
  );
}
