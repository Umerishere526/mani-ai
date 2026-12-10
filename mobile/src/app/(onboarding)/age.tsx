// ABOUTME: Verify Your Age: the first screen with a progress bar. A tap on a bracket saves it and moves on,
// ABOUTME: under 18 to We Care and everyone else to Terms & Privacy.

import { router } from 'expo-router';
import { View } from 'react-native';
import { BodyText, Heading, HeadingLine, OnboardingShell } from '@/components/onboarding';
import { AgeBracketList } from '@/components/onboarding/age';
import en from '@/dictionaries/en.json';
import { routeAfterAge } from '@/lib/onboarding/age';
import { useOnboardingAnswers } from '@/providers';
import type { AgeBracket } from '@/types/onboarding';

export default function AgeScreen() {
  const { answers, update } = useOnboardingAnswers();

  const select = (ageBracket: AgeBracket) => {
    update({ ageBracket });
    router.push(routeAfterAge(ageBracket));
  };

  return (
    <OnboardingShell route="/(onboarding)/age" canGoBack={false}>
      {/* The mockup sets the block a little below the top bar and leaves the rest of the room under the last capsule. */}
      <View className="flex-1">
        <HeadingLine />
        <Heading className="text-center">{en.onboarding.age.title}</Heading>
        <BodyText className="mt-4 mb-10 w-3/4 self-center text-center text-[16px]">{en.onboarding.age.intro}</BodyText>
        <AgeBracketList selected={answers?.ageBracket ?? null} onSelect={select} />
        <View style={{ flex: 3 }} />
      </View>
    </OnboardingShell>
  );
}
