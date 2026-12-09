// ABOUTME: Onboarding's "How mani Helps": three short sections to read, then Continue (Phase 2 lookbook, Part One),
// ABOUTME: spread over the screen in the mockup's proportions with Continue close under the sections.

import { View } from 'react-native';
import { CapsuleButton, Heading, OnboardingShell } from '@/components/onboarding';
import { HelpSection } from '@/components/onboarding/how-helps';
import en from '@/dictionaries/en.json';
import { pushNextRoute } from '@/lib/onboarding/navigation';

const ROUTE = '/(onboarding)/how-helps';

export default function HowHelpsScreen() {
  return (
    <OnboardingShell route={ROUTE}>
      <View className="flex-1">
        <View style={{ flex: 1 }} />
        <Heading>{en.onboarding.howHelps.title}</Heading>
        <View className="mt-8 gap-6">
          {en.onboarding.howHelps.sections.map((section) => (
            <HelpSection key={section.title} title={section.title} body={section.body} />
          ))}
        </View>
        <View className="min-h-8" style={{ flex: 2 }} />
        <CapsuleButton label={en.onboarding.continue} className="w-1/2 self-center" onPress={() => pushNextRoute(ROUTE)} />
        <View style={{ flex: 3 }} />
      </View>
    </OnboardingShell>
  );
}
