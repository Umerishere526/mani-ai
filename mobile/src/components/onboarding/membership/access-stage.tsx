// ABOUTME: Choose Your Access: individual membership or employer-sponsored access, kept with the answers and
// ABOUTME: sent to the profile as membership_access after sign-up. Continue hands the choice to the next stage.

import { View } from 'react-native';
import { BodyText, CapsuleButton, Heading, OnboardingShell } from '@/components/onboarding';
import en from '@/dictionaries/en.json';
import { MEMBERSHIP_ROUTE } from '@/lib/onboarding/membership';
import { useOnboardingAnswers } from '@/providers';
import type { MembershipAccess } from '@/types/onboarding';

const OPTIONS: MembershipAccess[] = ['individual', 'employer'];

export interface AccessStageProps {
  onContinue: (access: MembershipAccess) => void;
}

export function AccessStage({ onContinue }: AccessStageProps) {
  const { answers, update } = useOnboardingAnswers();
  const access = answers?.access ?? null;

  return (
    <OnboardingShell
      route={MEMBERSHIP_ROUTE}
      footer={
        <CapsuleButton
          label={en.onboarding.continue}
          disabled={access === null}
          onPress={() => {
            if (access) onContinue(access);
          }}
        />
      }
    >
      <Heading>{en.onboarding.membership.title}</Heading>
      <BodyText className="mt-3">{en.onboarding.membership.intro}</BodyText>
      <View className="mt-8 gap-3">
        {OPTIONS.map((option, index) => (
          <CapsuleButton
            key={option}
            shape="card"
            // The second card a shade lighter than the first, as screen 14a draws them.
            className={index > 0 && access !== option ? 'bg-tonal active:bg-moss' : undefined}
            label={en.onboarding.membership[option].label}
            detail={en.onboarding.membership[option].description}
            selected={access === option}
            onPress={() => update({ access: option })}
          />
        ))}
      </View>
    </OnboardingShell>
  );
}
