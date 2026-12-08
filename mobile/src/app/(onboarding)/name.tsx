// ABOUTME: What should we call you: the first question about the person, typed on one underlined line inside the
// ABOUTME: onboarding's one gradient, which opens out over the screen. Continue stays off until they have typed something.

import { useState } from 'react';
import { CapsuleButton, Heading, OnboardingShell } from '@/components/onboarding';
import { NameField, GradientBackdrop } from '@/components/onboarding/name';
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
    <OnboardingShell
      route={ROUTE}
      background={<GradientBackdrop />}
      footer={<CapsuleButton label={en.onboarding.continue} onPress={submit} disabled={trimmed === ''} />}
    >
      {/* The question sits in the upper part of the gradient's light and the field at its brightest. */}
      <Heading className="mt-16">{en.onboarding.name.title}</Heading>
      <NameField value={name} onChangeText={setTyped} onSubmitEditing={submit} />
    </OnboardingShell>
  );
}
