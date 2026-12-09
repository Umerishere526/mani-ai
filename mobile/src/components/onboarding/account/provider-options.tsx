// ABOUTME: The ways into an account on Create an Account and Welcome Back: the social providers a screen lists
// ABOUTME: (shown disabled, with one line under the group saying social sign-in is coming) and email, which opens the
// ABOUTME: form. Each capsule carries its logo in a column at the left, Google's and Facebook's in their brand colours.

import { Ionicons } from '@react-native-vector-icons/ionicons';
import type { ReactNode } from 'react';
import { View } from 'react-native';
import { BodyText, CapsuleButton } from '@/components/onboarding';
import en from '@/dictionaries/en.json';
import { colors } from '@/lib/tokens';
import { GoogleLogo } from './google-logo';

export type Provider = 'apple' | 'google' | 'facebook';

const ICON_SIZE = 22;
/** The labels a size smaller than other capsules', so the longest fits on one line beside its logo, as in the mockup. */
const LABEL_SIZE = 'text-[15px]';

/** Facebook's brand blue. */
const FACEBOOK_BLUE = '#1877F2';

const LOGO_OF: Record<Provider, ReactNode> = {
  apple: <Ionicons name="logo-apple" size={ICON_SIZE} color={colors.pearl} />,
  google: <GoogleLogo size={ICON_SIZE - 2} />,
  facebook: <Ionicons name="logo-facebook" size={ICON_SIZE} color={FACEBOOK_BLUE} />,
};

export interface ProviderOptionsProps {
  providers: readonly Provider[];
  onEmail: () => void;
  /** Marks the email capsule chosen while its form is open under it. */
  isEmailOpen?: boolean;
}

export function ProviderOptions({ providers, onEmail, isEmailOpen = false }: ProviderOptionsProps) {
  return (
    <View className="w-5/6 gap-3 self-center">
      {providers.map((provider) => (
        <CapsuleButton
          key={provider}
          label={en.onboarding.account[provider]}
          labelClassName={LABEL_SIZE}
          disabled
          icon={LOGO_OF[provider]}
        />
      ))}
      <CapsuleButton
        label={en.onboarding.account.email}
        labelClassName={LABEL_SIZE}
        selected={isEmailOpen}
        icon={<Ionicons name="mail-outline" size={ICON_SIZE} color={colors.pearl} />}
        onPress={onEmail}
      />
      {providers.length > 0 ? <BodyText className="text-center text-[12px] leading-[16px]">{en.onboarding.account.comingSoon}</BodyText> : null}
    </View>
  );
}
