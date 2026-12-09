// ABOUTME: How mani should speak to the person: one of the three conversation styles, kept with the answers
// ABOUTME: and sent to the profile as support_style after sign-up (Phase 2 lookbook, Part One).

import { View } from 'react-native';
import { BodyText, CapsuleButton, Heading, HeadingLine, OnboardingShell } from '@/components/onboarding';
import en from '@/dictionaries/en.json';
import { ladderShade } from '@/lib/onboarding/grid';
import { pushNextRoute } from '@/lib/onboarding/navigation';
import { useOnboardingAnswers } from '@/providers';
import type { ConversationStyle } from '@/types/chat';

const ROUTE = '/(onboarding)/style';
const STYLES: ConversationStyle[] = ['directive', 'reflective', 'supportive'];

export default function StyleScreen() {
  const { answers, update } = useOnboardingAnswers();
  const style = answers?.style ?? null;

  return (
    <OnboardingShell route={ROUTE}>
      <View className="flex-1">
        <HeadingLine />
        <Heading>{en.onboarding.style.title}</Heading>
        <BodyText className="mt-1 text-[17px] leading-[24px]">{en.onboarding.style.intro}</BodyText>
        <View className="mt-10 gap-5">
          {STYLES.map((option, index) => (
            <CapsuleButton
              key={option}
              className="py-2.5"
              shade={ladderShade(index, STYLES.length)}
              serifLabel
              labelClassName="text-[18px]"
              detailLines={2}
              label={en.chat.styles[option].label}
              detail={en.chat.styles[option].description}
              selected={style === option}
              onPress={() => update({ style: option })}
            />
          ))}
        </View>
        <BodyText className="mt-6 text-center text-[13px]">{en.onboarding.style.note}</BodyText>
        <CapsuleButton className="mt-8 py-2.5" label={en.onboarding.continue} disabled={style === null} onPress={() => pushNextRoute(ROUTE)} />
        <View style={{ flex: 2 }} />
      </View>
    </OnboardingShell>
  );
}
