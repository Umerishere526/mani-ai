// ABOUTME: Onboarding's "How are you feeling now?": one of eight shaded circles, outlined once chosen, saved to the
// ABOUTME: answers on Continue (Phase 2 lookbook, Part One).

import { useState } from 'react';
import { View } from 'react-native';
import { CapsuleButton, Heading, OnboardingShell } from '@/components/onboarding';
import { SelectionGrid, type SelectionGridOption } from '@/components/onboarding/selection';
import en from '@/dictionaries/en.json';
import { pushNextRoute } from '@/lib/onboarding/navigation';
import { useOnboardingAnswers } from '@/providers';
import type { Feeling } from '@/types/onboarding';

const ROUTE = '/(onboarding)/feeling';

const FEELINGS: readonly Feeling[] = ['calm', 'hopeful', 'stressed', 'worried', 'overwhelmed', 'frustrated', 'drained', 'unsure'];
const OPTIONS: SelectionGridOption<Feeling>[] = FEELINGS.map((value) => ({ value, label: en.onboarding.feeling.options[value] }));

export default function FeelingScreen() {
  const { answers, update } = useOnboardingAnswers();
  const [choice, setChoice] = useState<Feeling | null>(null);
  const feeling = choice ?? answers?.feeling ?? null;

  const handleContinue = () => {
    if (!feeling) return;
    update({ feeling });
    pushNextRoute(ROUTE);
  };

  return (
    <OnboardingShell route={ROUTE} fit>
      <View className="flex-1">
        {/* One line, as the mockup sets it, shrunk only as far as a narrow phone needs. */}
        <Heading className="text-center" numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.75}>
          {en.onboarding.feeling.title}
        </Heading>
        {/* The circles take the space between the heading and Continue, less a margin either side that sizes them a
            little under that space, so the heading and Continue each have room from the rows. */}
        <View className="flex-1 py-8">
          <SelectionGrid options={OPTIONS} selected={feeling ? [feeling] : []} onPress={setChoice} shape="circle" columns={2} shading="ladder" />
        </View>
        <CapsuleButton label={en.onboarding.continue} onPress={handleContinue} disabled={!feeling} />
      </View>
    </OnboardingShell>
  );
}
