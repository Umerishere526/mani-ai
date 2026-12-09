// ABOUTME: What should we call you: the question on one line over the deep top of onboarding's one gradient, the name
// ABOUTME: typed on its accent green, and Continue beneath, off until they have typed something.

import { useState } from 'react';
import { View } from 'react-native';
import { CapsuleButton, Heading, OnboardingShell } from '@/components/onboarding';
import { NameField, GradientBackdrop } from '@/components/onboarding/name';
import en from '@/dictionaries/en.json';
import { pushNextRoute } from '@/lib/onboarding/navigation';
import { useOnboardingAnswers } from '@/providers';

const ROUTE = '/(onboarding)/name';
const GAP = { flex: 1, maxHeight: 64 };
const CONTINUE_GAP = { flex: 1, maxHeight: 80 };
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
      {/* The gaps are the lookbook's with the keyboard up, so all of it stays above the keyboard; they shrink evenly
          where the keyboard leaves less room, and the rest of a taller screen is the gradient's light part. */}
      <View className="flex-1">
        <View style={GAP} />
        {/* A size down from the other headings keeps the question on one line on a 375-point phone. */}
        {/* At the shared heading size, shrunk only as far as one line needs on a narrow phone. */}
        <Heading numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.75}>
          {en.onboarding.name.title}
        </Heading>
        <View style={GAP} />
        <NameField value={name} onChangeText={setTyped} onSubmitEditing={submit} />
        <View style={CONTINUE_GAP} />
        <CapsuleButton label={en.onboarding.continue} onPress={submit} disabled={trimmed === ''} />
        <View style={{ flex: 2 }} />
      </View>
    </OnboardingShell>
  );
}
