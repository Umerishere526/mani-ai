// ABOUTME: Welcome back: sign in through a provider capsule or the email form it reveals, in Create an Account's
// ABOUTME: frame. The route guard moves a signed-in person on, so this screen never navigates itself after sign-in.

import { router } from 'expo-router';
import { useState } from 'react';
import { View } from 'react-native';
import { AuthLayout, AuthSwitchLink, CredentialsForm } from '@/components/auth';
import { OnboardingShell } from '@/components/onboarding';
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

  // Create an account's composition, its heading on the same line. Open, the email form joins the block under its
  // capsule, and the taller block sits nearer the top bar, with room for the keyboard.
  return (
    <OnboardingShell route={ROUTE} onBack={goToAccount}>
      <AuthLayout
        title={en.auth.signInTitle}
        intro={en.auth.signInIntro}
        headingAtTop={isEmailOpen}
        footer={<AuthSwitchLink prompt={en.auth.noAccount} linkLabel={en.auth.signUpLink} onPress={goToAccount} />}
      >
        <ProviderOptions providers={['apple', 'google', 'facebook']} isEmailOpen={isEmailOpen} onEmail={() => setIsEmailOpen(true)} />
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
      </AuthLayout>
    </OnboardingShell>
  );
}
