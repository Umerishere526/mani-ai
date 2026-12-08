// ABOUTME: Asks whether mani may send daily insights. Only the answer is kept for now: the system permission
// ABOUTME: prompt waits on expo-notifications, which is not installed (installs need muhammad's approval).

import { View } from 'react-native';
import { BodyText, CapsuleButton, Heading, OnboardingShell } from '@/components/onboarding';
import en from '@/dictionaries/en.json';
import { pushNextRoute } from '@/lib/onboarding/navigation';
import { useOnboardingAnswers } from '@/providers';
import type { OnboardingAnswers } from '@/types/onboarding';

const ROUTE = '/(onboarding)/notifications';

export default function NotificationsScreen() {
  const { update } = useOnboardingAnswers();

  const choose = (notifications: NonNullable<OnboardingAnswers['notifications']>) => {
    update({ notifications });
    pushNextRoute(ROUTE);
  };

  return (
    <OnboardingShell route={ROUTE}>
      <Heading>{en.onboarding.notifications.title}</Heading>
      <BodyText className="mt-3">{en.onboarding.notifications.body}</BodyText>
      <View className="mt-8 w-3/4 gap-3 self-center">
        <CapsuleButton label={en.onboarding.notifications.enable} onPress={() => choose('enabled')} />
        <CapsuleButton label={en.onboarding.notifications.notNow} onPress={() => choose('notNow')} />
      </View>
    </OnboardingShell>
  );
}
