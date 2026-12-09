// ABOUTME: Welcome [name], the last onboarding screen, shown once the account exists and the answers are saved: the
// ABOUTME: spirit large above the greeting and one Let's Chat capsule that completes onboarding and opens Home.

import { router } from 'expo-router';
import { useWindowDimensions, View } from 'react-native';
import { Spirit } from '@/components/exercises';
import { CapsuleButton, Heading, OnboardingShell } from '@/components/onboarding';
import en from '@/dictionaries/en.json';
import { fillTemplate } from '@/lib/utils';
import { useOnboarding } from '@/providers';

const ROUTE = '/welcome';
const SPIRIT_OF_WIDTH = 0.6;

export default function WelcomeScreen() {
  const { width } = useWindowDimensions();
  const { nickname, finishWelcome } = useOnboarding();
  const title = nickname ? fillTemplate(en.welcome.titleNamed, { name: nickname }) : en.welcome.title;

  const letsChat = () => {
    finishWelcome();
    router.replace('/');
  };

  // The lookbook's proportions: the spirit in the upper third, the greeting two thirds of the way down and Let's Chat
  // just under it, with equal room above the spirit, between it and the greeting, and below Let's Chat.
  return (
    <OnboardingShell glow="central" route={ROUTE} canGoBack={false}>
      <View className="flex-1 items-center">
        <View className="flex-1" />
        <Spirit size={width * SPIRIT_OF_WIDTH} accessibilityLabel={en.onboarding.meet.spiritLabel} />
        <View className="flex-1" />
        <Heading className="text-center">{title}</Heading>
        <CapsuleButton label={en.welcome.letsChat} className="mt-12 w-3/4" onPress={letsChat} />
        <View className="flex-1" />
      </View>
    </OnboardingShell>
  );
}
