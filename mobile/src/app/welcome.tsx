// ABOUTME: Welcome [name], the last onboarding screen, shown once the account exists and the answers are saved: the
// ABOUTME: spirit large above the greeting and one Let's Chat capsule that completes onboarding and opens Home.

import { router } from 'expo-router';
import { useWindowDimensions, View } from 'react-native';
import { useSharedValue } from 'react-native-reanimated';
import { Spirit } from '@/components/exercises';
import { CapsuleButton, Heading, OnboardingShell } from '@/components/onboarding';
import en from '@/dictionaries/en.json';
import { fillTemplate } from '@/lib/utils';
import { useOnboarding } from '@/providers';

const ROUTE = '/welcome';
const SPIRIT_OF_WIDTH = 0.6;

export default function WelcomeScreen() {
  const { width } = useWindowDimensions();
  const voice = useSharedValue(0);
  const { nickname, finishWelcome } = useOnboarding();
  const title = nickname ? fillTemplate(en.welcome.titleNamed, { name: nickname }) : en.welcome.title;

  const letsChat = () => {
    finishWelcome();
    router.replace('/');
  };

  return (
    <OnboardingShell
      glow="upper"
      route={ROUTE}
      canGoBack={false}
      footer={<CapsuleButton label={en.welcome.letsChat} className="w-1/2 self-center" onPress={letsChat} />}
    >
      <View className="flex-1 items-center justify-center">
        <Spirit size={width * SPIRIT_OF_WIDTH} voice={voice} accessibilityLabel={en.onboarding.meet.spiritLabel} />
        <Heading className="mt-2 text-center">{title}</Heading>
      </View>
    </OnboardingShell>
  );
}
