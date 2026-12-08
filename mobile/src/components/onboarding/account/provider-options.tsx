// ABOUTME: The ways into an account on Create an Account and Welcome Back: the social providers a screen lists
// ABOUTME: (shown but disabled until social sign-in is set up) and email, which opens the form. Each capsule carries its logo.

import { Ionicons } from '@react-native-vector-icons/ionicons';
import type { ComponentProps } from 'react';
import { View } from 'react-native';
import { CapsuleButton } from '@/components/onboarding';
import en from '@/dictionaries/en.json';
import { colors } from '@/lib/tokens';

type IconName = ComponentProps<typeof Ionicons>['name'];

export type Provider = 'apple' | 'google' | 'facebook';

const ICON_SIZE = 14;

const ICON_OF: Record<Provider, IconName> = { apple: 'logo-apple', google: 'logo-google', facebook: 'logo-facebook' };

export interface ProviderOptionsProps {
  providers: readonly Provider[];
  onEmail: () => void;
  /** Marks the email capsule chosen while its form is open under it. */
  isEmailOpen?: boolean;
}

export function ProviderOptions({ providers, onEmail, isEmailOpen = false }: ProviderOptionsProps) {
  return (
    <View className="w-3/4 gap-3 self-center">
      {providers.map((provider) => (
        <CapsuleButton
          key={provider}
          label={en.onboarding.account[provider]}
          detail={en.onboarding.account.comingSoon}
          disabled
          icon={<Ionicons name={ICON_OF[provider]} size={ICON_SIZE} color={colors.pearl} />}
        />
      ))}
      <CapsuleButton
        label={en.onboarding.account.email}
        selected={isEmailOpen}
        icon={<Ionicons name="mail-outline" size={ICON_SIZE} color={isEmailOpen ? colors.primary[900] : colors.pearl} />}
        onPress={onEmail}
      />
    </View>
  );
}
