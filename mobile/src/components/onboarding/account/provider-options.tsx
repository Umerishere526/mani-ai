// ABOUTME: The ways into an account on Create an Account and Welcome Back: the social providers a screen lists
// ABOUTME: (shown disabled, with one line under the group saying social sign-in is coming) and email, which opens the
// ABOUTME: form. Each capsule carries its logo beside its label.

import { Ionicons } from '@react-native-vector-icons/ionicons';
import type { ComponentProps } from 'react';
import { View } from 'react-native';
import { BodyText, CapsuleButton } from '@/components/onboarding';
import en from '@/dictionaries/en.json';
import { colors } from '@/lib/tokens';

type IconName = ComponentProps<typeof Ionicons>['name'];

export type Provider = 'apple' | 'google' | 'facebook';

const ICON_SIZE = 22;

const ICON_OF: Record<Provider, IconName> = { apple: 'logo-apple', google: 'logo-google', facebook: 'logo-facebook' };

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
          disabled
          icon={<Ionicons name={ICON_OF[provider]} size={ICON_SIZE} color={colors.pearl} />}
        />
      ))}
      <CapsuleButton
        label={en.onboarding.account.email}
        selected={isEmailOpen}
        icon={<Ionicons name="mail-outline" size={ICON_SIZE} color={colors.pearl} />}
        onPress={onEmail}
      />
      {providers.length > 0 ? <BodyText className="text-center text-[12px] leading-[16px]">{en.onboarding.account.comingSoon}</BodyText> : null}
    </View>
  );
}
