// ABOUTME: The individual plans: monthly, annual (chosen by default) and the 7-day trial. There is no payment
// ABOUTME: integration yet: the choice is kept on the device with the answers and nothing is charged or subscribed.

import { useState } from 'react';
import { View } from 'react-native';
import { BodyText, CapsuleButton, OnboardingShell } from '@/components/onboarding';
import { Text } from '@/components/shared';
import en from '@/dictionaries/en.json';
import { MEMBERSHIP_ROUTE } from '@/lib/onboarding/membership';
import { pushNextRoute } from '@/lib/onboarding/navigation';
import { useOnboardingAnswers } from '@/providers';
import { PlanCard } from './plan-card';
import type { MembershipPlan } from '@/types/onboarding';

const PLANS: MembershipPlan[] = ['monthly', 'annual', 'trial'];
const LINKS = [en.onboarding.membership.termsLink, en.onboarding.membership.privacyLink, en.onboarding.membership.restoreLink];

export interface PlansStageProps {
  onBack: () => void;
}

export function PlansStage({ onBack }: PlansStageProps) {
  const { answers, update } = useOnboardingAnswers();
  const [plan, setPlan] = useState<MembershipPlan>(answers?.plan ?? 'annual');

  const handleContinue = () => {
    update({ plan });
    pushNextRoute(MEMBERSHIP_ROUTE);
  };

  return (
    <OnboardingShell
      route={MEMBERSHIP_ROUTE}
      onBack={onBack}
      footer={
        <View className="gap-3">
          <CapsuleButton label={en.onboarding.continue} onPress={handleContinue} />
          <BodyText className="text-center text-[12px]">{en.onboarding.membership.renews}</BodyText>
          {/* Plain text until the Terms, Privacy and purchase-restore destinations exist. */}
          <Text className="text-center font-body text-[12px] text-stone">{LINKS.join(' · ')}</Text>
        </View>
      }
    >
      <View className="mt-8 gap-3" accessibilityRole="radiogroup">
        {PLANS.map((option) => (
          <PlanCard key={option} plan={option} selected={plan === option} onPress={setPlan} />
        ))}
      </View>
    </OnboardingShell>
  );
}

