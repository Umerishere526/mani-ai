// ABOUTME: What should mani call you: the first question about the person, answered on one underlined line
// ABOUTME: beneath the spirit's glow. Continue stays off until they have typed something.

import { useState } from 'react';
import { CapsuleButton, OnboardingShell } from '@/components/onboarding';
import { GlowHeading, NameField } from '@/components/onboarding/name';
import en from '@/dictionaries/en.json';
import { pushNextRoute } from '@/lib/onboarding/navigation';
import { useOnboardingAnswers } from '@/providers';

const ROUTE = '/(onboarding)/name';

export default function NameScreen() {
  const { answers, update } = useOnboardingAnswers();
  const [typed, setTyped] = useState<string | null>(null);
  const name = typed ?? answers?.nickname ?? '';
  const trimmed = name.trim();

  const submit = () => {
    if (trimmed === '') return;
    update({ nickname: trimmed });
    pushNextRoute(ROUTE);
  };

  return (
    <OnboardingShell route={ROUTE} glow="upper" footer={<CapsuleButton label={en.onboarding.continue} onPress={submit} disabled={trimmed === ''} />}>
      <GlowHeading />
      <NameField value={name} onChangeText={setTyped} onSubmitEditing={submit} />
    </OnboardingShell>
  );
}
