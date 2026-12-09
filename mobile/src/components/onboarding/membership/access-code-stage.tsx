// ABOUTME: Activate Your Access: the organization access code for employer-sponsored access. No verification
// ABOUTME: exists yet, so any non-blank code is accepted and kept on the device with the answers.

import { useState } from 'react';
import { View } from 'react-native';
import { BodyText, CapsuleButton, Heading, OnboardingShell } from '@/components/onboarding';
import { TextInput } from '@/components/shared';
import en from '@/dictionaries/en.json';
import { MEMBERSHIP_ROUTE } from '@/lib/onboarding/membership';
import { pushNextRoute } from '@/lib/onboarding/navigation';
import { colors } from '@/lib/tokens';
import { useOnboardingAnswers } from '@/providers';

export interface AccessCodeStageProps {
  onBack: () => void;
}

export function AccessCodeStage({ onBack }: AccessCodeStageProps) {
  const { answers, update } = useOnboardingAnswers();
  const [code, setCode] = useState(answers?.accessCode ?? '');
  const trimmed = code.trim();

  const handleVerify = () => {
    update({ accessCode: trimmed });
    pushNextRoute(MEMBERSHIP_ROUTE);
  };

  return (
    <OnboardingShell route={MEMBERSHIP_ROUTE} onBack={onBack}>
      <View className="flex-1">
        <View style={{ flex: 2 }} />
        <Heading className="text-center">{en.onboarding.membership.activateTitle}</Heading>
        <BodyText className="mt-4 text-center text-[16px] leading-[24px]">{en.onboarding.membership.activateIntro}</BodyText>
        <TextInput
          className="mt-10 rounded-2xl border-hairline border-outline bg-tonal px-5 py-4 font-body text-[15px] text-pearl"
          value={code}
          onChangeText={setCode}
          placeholder={en.onboarding.membership.codePlaceholder}
          placeholderTextColor={colors.sage}
          autoCapitalize="characters"
          autoCorrect={false}
          returnKeyType="done"
          onSubmitEditing={trimmed === '' ? undefined : handleVerify}
          accessibilityLabel={en.onboarding.membership.codePlaceholder}
        />
        <CapsuleButton className="mt-6" label={en.onboarding.membership.verify} disabled={trimmed === ''} onPress={handleVerify} />
        <BodyText className="mt-10 text-center text-[14px]">{en.onboarding.membership.noCode}</BodyText>
        <View style={{ flex: 3 }} />
      </View>
    </OnboardingShell>
  );
}
