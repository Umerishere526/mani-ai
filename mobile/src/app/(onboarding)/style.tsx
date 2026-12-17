// ABOUTME: How mani should speak to the person: one of the three conversation styles, kept with the answers
// ABOUTME: and sent to the profile as support_style after sign-up (Phase 2 lookbook, Part One).

import { View } from 'react-native';
import { BodyText, CapsuleButton, HeadingLine, LogoHeading, OnboardingShell } from '@/components/onboarding';
import en from '@/dictionaries/en.json';
import { ladderShade } from '@/lib/onboarding/grid';
import { pushNextRoute } from '@/lib/onboarding/navigation';
import { useOnboardingAnswers } from '@/providers';
import type { ConversationStyle } from '@/types/chat';

const ROUTE = '/(onboarding)/style';
// In the order Chat offers them (Manasa, 2026-12-16).
const STYLES: ConversationStyle[] = ['directive', 'supportive', 'reflective'];
// Each capsule holds its label and two lines of description with the content centred in that height, so a description
// on one line sits mid-capsule instead of leaving its spare line at the foot (Manasa, 2026-12-16).
const CAPSULE_HEIGHT = { minHeight: 88 } as const;
// The logo in the title a little smaller than other titles' (Manasa, 2026-12-16).
const TITLE_LOGO_HEIGHT = 22;

export default function StyleScreen() {
  const { answers, update } = useOnboardingAnswers();
  const style = answers?.style ?? null;
  const copy = en.onboarding.style;

  return (
    <OnboardingShell route={ROUTE}>
      <View className="flex-1">
        <HeadingLine />
        <LogoHeading lead={copy.titleLead} tail={copy.titleTail} accessibilityLabel={copy.title} logoHeight={TITLE_LOGO_HEIGHT} />
        {/* The line under the title set a little lower (Manasa, 2026-12-16). */}
        <BodyText className="mt-4.5 text-[17px] leading-[24px]">{copy.intro}</BodyText>
        <View className="mt-10 gap-5">
          {STYLES.map((option, index) => (
            <CapsuleButton
              key={option}
              className="py-2.5"
              style={CAPSULE_HEIGHT}
              shade={ladderShade(index, STYLES.length)}
              serifLabel
              labelClassName="text-[18px]"
              label={en.chat.styles[option].label}
              detail={en.chat.styles[option].description}
              selected={style === option}
              onPress={() => update({ style: option })}
            />
          ))}
        </View>
        <BodyText className="mt-6 text-center text-[13px]">{copy.note}</BodyText>
        <CapsuleButton className="mt-8 py-2.5" label={en.onboarding.continue} disabled={style === null} onPress={() => pushNextRoute(ROUTE)} />
        <View style={{ flex: 2 }} />
      </View>
    </OnboardingShell>
  );
}
