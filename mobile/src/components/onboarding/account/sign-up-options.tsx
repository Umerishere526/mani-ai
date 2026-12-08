// ABOUTME: The ways to create an account: Apple, Google and Facebook (shown but disabled until social sign-in is
// ABOUTME: set up) and email, which opens the sign-up form. Each capsule carries its provider's logo.

import { Ionicons } from '@react-native-vector-icons/ionicons';
import type { ComponentProps } from 'react';
import { View } from 'react-native';
import { CapsuleButton } from '@/components/onboarding';
import en from '@/dictionaries/en.json';
import { colors } from '@/lib/tokens';

type IconName = ComponentProps<typeof Ionicons>['name'];

const ICON_SIZE = 18;

const PROVIDERS: { label: string; icon: IconName }[] = [
  { label: en.onboarding.account.apple, icon: 'logo-apple' },
  { label: en.onboarding.account.google, icon: 'logo-google' },
  { label: en.onboarding.account.facebook, icon: 'logo-facebook' },
];

export interface SignUpOptionsProps {
  onEmail: () => void;
}

export function SignUpOptions({ onEmail }: SignUpOptionsProps) {
  return (
    <View className="gap-3">
      {PROVIDERS.map(({ label, icon }) => (
        <CapsuleButton
          key={icon}
          label={label}
          detail={en.onboarding.account.comingSoon}
          disabled
          icon={<Ionicons name={icon} size={ICON_SIZE} color={colors.pearl} />}
        />
      ))}
      <CapsuleButton
        label={en.onboarding.account.email}
        icon={<Ionicons name="mail-outline" size={ICON_SIZE} color={colors.pearl} />}
        onPress={onEmail}
      />
    </View>
  );
}
