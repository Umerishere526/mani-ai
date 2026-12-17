// ABOUTME: Onboarding's "How mani Helps": the heading with mani's logo, three short sections to read, then Continue at
// ABOUTME: the foot of the screen, as Manasa placed it after the Phase 2 lookbook (Part One).

import { Fragment } from 'react';
import { View } from 'react-native';
import { CapsuleButton, HeadingLine, LogoHeading, OnboardingShell } from '@/components/onboarding';
import { HelpSection } from '@/components/onboarding/how-helps';
import { Divider } from '@/components/shared';
import en from '@/dictionaries/en.json';
import { pushNextRoute } from '@/lib/onboarding/navigation';

const ROUTE = '/(onboarding)/how-helps';

export default function HowHelpsScreen() {
  const copy = en.onboarding.howHelps;

  return (
    <OnboardingShell route={ROUTE}>
      <View className="flex-1">
        <HeadingLine />
        <LogoHeading lead={copy.titleLead} tail={copy.titleTail} accessibilityLabel={copy.title} />
        {/* The sections spaced well apart with a faint line between each, so each reads on its own, the block a little
            lower under the heading (Manasa, 2026-12-16). */}
        <View className="mt-14 gap-6">
          {copy.sections.map((section, index) => (
            <Fragment key={section.title}>
              {index > 0 ? <Divider /> : null}
              <HelpSection title={section.title} body={section.body} />
            </Fragment>
          ))}
        </View>
        <View className="min-h-8" style={{ flex: 5 }} />
        <CapsuleButton label={en.onboarding.continue} className="w-1/2 self-center" onPress={() => pushNextRoute(ROUTE)} />
      </View>
    </OnboardingShell>
  );
}
