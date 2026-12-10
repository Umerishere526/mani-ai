// ABOUTME: Asks whether mani may send daily insights. Enable opens the phone's permission prompt and keeps what the
// ABOUTME: person allowed; Not Now moves on without asking. Either way onboarding continues.

import * as Notifications from 'expo-notifications';
import { View } from 'react-native';
import { BodyText, CapsuleButton, HeadingLine, LogoHeading, OnboardingShell } from '@/components/onboarding';
import en from '@/dictionaries/en.json';
import { useAsyncAction } from '@/hooks/useAsyncAction';
import { pushNextRoute } from '@/lib/onboarding/navigation';
import { notificationAnswer } from '@/lib/onboarding/notifications';
import { useOnboardingAnswers } from '@/providers';

const ROUTE = '/(onboarding)/notifications';

export default function NotificationsScreen() {
  const { update } = useOnboardingAnswers();

  const notNow = () => {
    update({ notifications: 'notNow' });
    pushNextRoute(ROUTE);
  };

  // A prompt that fails to open must not hold the person on this screen, so onboarding moves on regardless.
  const enable = useAsyncAction(async () => {
    try {
      update({ notifications: notificationAnswer(await Notifications.requestPermissionsAsync()) });
    } finally {
      pushNextRoute(ROUTE);
    }
  });

  return (
    <OnboardingShell route={ROUTE}>
      <View className="flex-1">
        <HeadingLine />
        <LogoHeading tail={en.onboarding.notifications.titleTail} accessibilityLabel={en.onboarding.notifications.title} />
        <BodyText className="mt-6 text-[17px] leading-[26px]">{en.onboarding.notifications.body}</BodyText>
        <View className="min-h-10" style={{ flex: 2 }} />
        <View className="w-5/6 gap-5 self-center">
          <CapsuleButton label={en.onboarding.notifications.enable} disabled={enable.isRunning} onPress={() => enable.run()} />
          <CapsuleButton label={en.onboarding.notifications.notNow} disabled={enable.isRunning} onPress={notNow} />
        </View>
        <View style={{ flex: 3 }} />
      </View>
    </OnboardingShell>
  );
}
