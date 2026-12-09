// ABOUTME: What should we call you: the question on the deep top of onboarding's one gradient, the name typed into its
// ABOUTME: light part, and a solid green Continue just beneath, off until they have typed something.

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
      {/* The question sits on the gradient's deep top, wrapping onto two lines as the lookbook sets it. */}
      <Heading className="mt-16 max-w-[70%]">{en.onboarding.name.title}</Heading>
      <NameField value={name} onChangeText={setTyped} onSubmitEditing={submit} />
      <CapsuleButton className="mt-10" onLight label={en.onboarding.continue} onPress={submit} disabled={trimmed === ''} />
    </OnboardingShell>
  );
}
