// ABOUTME: What should we call you: the first question about the person, typed on one underlined line under the
// ABOUTME: onboarding's one gradient, with Continue just beneath it, off until they have typed something.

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
    <OnboardingShell route={ROUTE} background={<GradientBackdrop />}>
      {/* The question sits under the gradient's light, wrapping onto two lines as the lookbook sets it. */}
      <Heading className="mt-16 max-w-[70%]">{en.onboarding.name.title}</Heading>
      <NameField value={name} onChangeText={setTyped} onSubmitEditing={submit} />
      <CapsuleButton className="mt-10" label={en.onboarding.continue} onPress={submit} disabled={trimmed === ''} />
    </OnboardingShell>
  );
}
