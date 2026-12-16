// ABOUTME: Onboarding's "What would you like to focus on?": as many of ten circles as the person likes, saved to
// ABOUTME: the answers on Continue (Phase 2 lookbook, Part One).

import { useState } from 'react';
import { View } from 'react-native';
import { BodyText, CapsuleButton, Heading, OnboardingShell } from '@/components/onboarding';
import { SelectionGrid, type SelectionGridOption } from '@/components/onboarding/selection';
import en from '@/dictionaries/en.json';
import { pushNextRoute } from '@/lib/onboarding/navigation';
import { toggle } from '@/lib/onboarding/selection';
import { useOnboardingAnswers } from '@/providers';
import type { FocusArea } from '@/types/onboarding';

const ROUTE = '/(onboarding)/focus';

const AREAS: readonly FocusArea[] = [
  'sleep',
  'stress',
  'relationships',
  'worry',
  'anxiety',
  'boundaries',
  'burnout',
  'emotionalIntelligence',
  'habits',
  'workplace',
];
const OPTIONS: SelectionGridOption<FocusArea>[] = AREAS.map((value) => ({ value, label: en.onboarding.focus.areas[value] }));

export default function FocusScreen() {
  const { answers, update } = useOnboardingAnswers();
  const [choice, setChoice] = useState<FocusArea[] | null>(null);
  const focusAreas = choice ?? answers?.focusAreas ?? [];

  const handleContinue = () => {
    if (focusAreas.length === 0) return;
    update({ focusAreas });
    pushNextRoute(ROUTE);
  };

  return (
    <OnboardingShell fit route={ROUTE}>
      <View className="flex-1">
        {/* The title and its line set a little lower on the screen (Manasa, 2026-12-16). */}
        <View className="mt-2 gap-3">
          <Heading className="text-center">{en.onboarding.focus.title}</Heading>
          <BodyText className="text-center">{en.onboarding.focus.intro}</BodyText>
        </View>
        {/* The grid centres its rows in this space, so the room above them matches the room down to Continue. */}
        <View className="flex-1 py-4">
          <SelectionGrid
            options={OPTIONS}
            selected={focusAreas}
            onPress={(area) => setChoice(toggle(focusAreas, area))}
            shape="circle"
            columns={3}
          />
        </View>
        <CapsuleButton label={en.onboarding.continue} onPress={handleContinue} disabled={focusAreas.length === 0} />
      </View>
    </OnboardingShell>
  );
}
