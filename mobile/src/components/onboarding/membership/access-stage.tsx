// ABOUTME: Choose Your Access: individual membership or employer-sponsored access, kept with the answers and
// ABOUTME: sent to the profile as membership_access after sign-up. Continue hands the choice to the next stage.

import { View } from 'react-native';
import { BodyText, CapsuleButton, Heading, HeadingLine, OnboardingShell } from '@/components/onboarding';
import en from '@/dictionaries/en.json';
import { ladderShade } from '@/lib/onboarding/grid';
import { MEMBERSHIP_ROUTE } from '@/lib/onboarding/membership';
import { useOnboardingAnswers } from '@/providers';
import type { MembershipAccess } from '@/types/onboarding';

const OPTIONS: MembershipAccess[] = ['individual', 'employer'];
/** The lookbook draws the two access cards taller than the default card, and Manasa a little taller still (2026-12-16). */
const CARD_PADDING = { paddingVertical: 40 } as const;

export interface AccessStageProps {
  onContinue: (access: MembershipAccess) => void;
}

export function AccessStage({ onContinue }: AccessStageProps) {
  const { answers, update } = useOnboardingAnswers();
  const access = answers?.access ?? null;

  return (
    <OnboardingShell route={MEMBERSHIP_ROUTE}>
      <View className="flex-1">
        <HeadingLine />
        {/* The layout set a little higher than the other screens' headings (Manasa, 2026-12-16). */}
        <Heading className="-mt-2">{en.onboarding.membership.title}</Heading>
        <BodyText className="mt-3 text-[17px] leading-[24px]">{en.onboarding.membership.intro}</BodyText>
        <View className="mt-10 gap-5">
          {OPTIONS.map((option, index) => (
            <CapsuleButton
              key={option}
              shape="card"
              style={CARD_PADDING}
              shade={ladderShade(index, OPTIONS.length)}
              labelClassName="text-center"
              label={en.onboarding.membership[option].label}
              detail={en.onboarding.membership[option].description}
              selected={access === option}
              onPress={() => update({ access: option })}
            />
          ))}
        </View>
        <View className="min-h-8" style={{ flex: 3 }} />
        <CapsuleButton
          label={en.onboarding.continue}
          disabled={access === null}
          onPress={() => {
            if (access) onContinue(access);
          }}
        />
        <View style={{ flex: 2 }} />
      </View>
    </OnboardingShell>
  );
}
