// ABOUTME: The individual plans under Choose Your Membership: monthly, annual (in the middle, the ombre's lightest green
// ABOUTME: and larger) and the 7-day trial, none chosen until the person picks one. No payment yet: nothing is charged.

import { useState } from 'react';
import { View } from 'react-native';
import { BodyText, CapsuleButton, Heading, OnboardingShell } from '@/components/onboarding';
import { Text } from '@/components/shared';
import en from '@/dictionaries/en.json';
import { MEMBERSHIP_ROUTE } from '@/lib/onboarding/membership';
import { pushNextRoute } from '@/lib/onboarding/navigation';
import { useOnboardingAnswers } from '@/providers';
import { colors } from '@/lib/tokens';
import { PlanCard } from './plan-card';
import type { MembershipPlan } from '@/types/onboarding';

const PLANS: MembershipPlan[] = ['monthly', 'annual', 'trial'];
/** The ombre's last, lightest green goes to the annual plan in the middle, the one the screen puts forward. */
const SHADES: Record<MembershipPlan, string> = { monthly: colors.support, annual: colors.moss, trial: colors.tonal };
const FEATURED: MembershipPlan = 'annual';
const LINKS = [en.onboarding.membership.termsLink, en.onboarding.membership.privacyLink, en.onboarding.membership.restoreLink];

export interface PlansStageProps {
  onBack: () => void;
}

export function PlansStage({ onBack }: PlansStageProps) {
  const { answers, update } = useOnboardingAnswers();
  const [plan, setPlan] = useState<MembershipPlan | null>(answers?.plan ?? null);

  const handleContinue = () => {
    if (!plan) return;
    update({ plan });
    pushNextRoute(MEMBERSHIP_ROUTE);
  };

  return (
    <OnboardingShell route={MEMBERSHIP_ROUTE} onBack={onBack}>
      <View className="flex-1">
        <View style={{ flex: 2 }} />
        {/* The heading and its line sit close over the cards, on the cards' left edge (Manasa, 2026-12-16). */}
        <Heading level={2}>{en.onboarding.membership.plansTitle}</Heading>
        <BodyText className="mb-5 mt-1.5">{en.onboarding.membership.plansIntro}</BodyText>
        <View className="gap-3" accessibilityRole="radiogroup">
          {PLANS.map((option) => (
            <PlanCard key={option} plan={option} shade={SHADES[option]} featured={option === FEATURED} selected={plan === option} onPress={setPlan} />
          ))}
        </View>
        <View className="min-h-8" style={{ flex: 3 }} />
        <CapsuleButton className="mx-3" label={en.onboarding.continue} onPress={handleContinue} disabled={!plan} />
        <BodyText className="mt-5 text-center text-[13px]">{en.onboarding.membership.renews}</BodyText>
        {/* Plain text until the Terms, Privacy and purchase-restore destinations exist. */}
        <Text className="mt-3 text-center font-body text-[12px] text-stone">{LINKS.join(' · ')}</Text>
        <View style={{ flex: 3 }} />
      </View>
    </OnboardingShell>
  );
}
