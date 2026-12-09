// ABOUTME: Welcome back: sign in through a provider capsule or the email form it reveals, in Create an Account's
// ABOUTME: frame. The route guard moves a signed-in person on, so this screen never navigates itself after sign-in.

import { router } from 'expo-router';
import { useState } from 'react';
import { View } from 'react-native';
import { AuthSwitchLink, CredentialsForm } from '@/components/auth';
import { BodyText, Heading, OnboardingShell } from '@/components/onboarding';
import { ProviderOptions } from '@/components/onboarding/account';
import en from '@/dictionaries/en.json';
import { useAsyncAction } from '@/hooks/useAsyncAction';
import { sessionManager } from '@/lib/api';
import { errorMessage } from '@/lib/utils';

const ROUTE = '/sign-in';

/** Back to Create an Account when this screen was opened from it. Opened first (a returning person signed out on this
 * device, or a deep link), there is nothing beneath it, so a new account starts where onboarding does. */
function goToAccount() {
  if (router.canGoBack()) router.back();
  else router.replace('/(onboarding)/breath');
}

export default function SignInScreen() {
  const [isEmailOpen, setIsEmailOpen] = useState(false);
  const signIn = useAsyncAction((email: string, password: string) => sessionManager.signIn(email, password));

  // Closed, the heading, the providers and the sign-up line sit as one block a little above the middle, as in the
  // lookbook. Open, the email form joins the block under its capsule and the block rises towards the top bar to make
  // room for it and the keyboard.
  return (
    <OnboardingShell route={ROUTE} onBack={goToAccount}>
      <View className="flex-1">
        <View style={{ flex: isEmailOpen ? 1 : 2 }} />
        <Heading className="text-center">{en.auth.signInTitle}</Heading>
        <BodyText className="mt-1 text-center">{en.auth.signInIntro}</BodyText>
        <View className="mt-8">
          <ProviderOptions providers={['apple', 'google', 'facebook']} isEmailOpen={isEmailOpen} onEmail={() => setIsEmailOpen(true)} />
        </View>
        {isEmailOpen ? (
          <View className="mt-8 w-5/6 self-center">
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
        <View className={isEmailOpen ? 'mt-8' : 'mt-12'}>
          <AuthSwitchLink prompt={en.auth.noAccount} linkLabel={en.auth.signUpLink} onPress={goToAccount} />
        </View>
        <View style={{ flex: isEmailOpen ? 2 : 3 }} />
      </View>
    </OnboardingShell>
  );
}
