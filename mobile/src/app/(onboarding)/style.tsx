// ABOUTME: How mani should speak to the person: one of the three conversation styles, kept with the answers
// ABOUTME: and sent to the profile as support_style after sign-up (Phase 2 lookbook, Part One).

import { View } from 'react-native';
import { BodyText, CapsuleButton, Heading, OnboardingShell } from '@/components/onboarding';
import en from '@/dictionaries/en.json';
import { pushNextRoute } from '@/lib/onboarding/navigation';
import { useOnboardingAnswers } from '@/providers';
import type { ConversationStyle } from '@/types/chat';

const ROUTE = '/(onboarding)/style';
const STYLES: ConversationStyle[] = ['directive', 'reflective', 'supportive'];

export default function StyleScreen() {
  const { answers, update } = useOnboardingAnswers();
  const style = answers?.style ?? null;

  return (
    <OnboardingShell
      route={ROUTE}
      footer={<CapsuleButton label={en.onboarding.continue} disabled={style === null} onPress={() => pushNextRoute(ROUTE)} />}
    >
      <Heading>{en.onboarding.style.title}</Heading>
      <BodyText className="mt-3">{en.onboarding.style.intro}</BodyText>
      <View className="mt-8 gap-3">
        {STYLES.map((option) => (
          <CapsuleButton
            key={option}
            className="py-4"
            serifLabel
            label={en.onboarding.style.options[option].label}
            detail={en.onboarding.style.options[option].description}
            selected={style === option}
            onPress={() => update({ style: option })}
          />
        ))}
      </View>
      <BodyText className="mt-6 text-center text-[13px]">{en.onboarding.style.note}</BodyText>
    </OnboardingShell>
  );
}
