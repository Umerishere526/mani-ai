// ABOUTME: The Home screen's frame: the plain mani green, the top bar, the greeting, the themes row, the capsules spread
// ABOUTME: down the screen and the bottom navigation; the route decides the greeting and loads today's exercise.

import { ScrollView, View } from 'react-native';
import { AppHeader, BottomNav } from '@/components/shared';
import { HomeActions, type HomeActionsProps } from './home-actions';
import { HomeGreeting } from './home-greeting';
import { HomeThemeRow } from './home-theme-row';

export interface HomeScreenContentProps extends HomeActionsProps {
  greeting: string;
  greetingKnown: boolean;
  onThemePress: (theme: string) => void;
}

export function HomeScreenContent({ greeting, greetingKnown, onThemePress, onStartChatting, ...actions }: HomeScreenContentProps) {
  return (
    <View className="flex-1 bg-primary-900">
      <AppHeader transparent onNewChatPress={onStartChatting} />
      {/* The plain green behind the ombre capsules, as Manasa asked on the review call; the content spreads down a tall
          screen, a fifth of the spare room above the greeting so it sits a little under the bar, as Lolly asked, and the
          rest between the themes and the capsules and below them. */}
      <ScrollView className="flex-1" contentContainerClassName="grow px-5 pb-6 pt-2" showsVerticalScrollIndicator={false}>
        <View className="min-h-4" style={{ flex: 0.5 }} />
        <HomeGreeting text={greeting} known={greetingKnown} />
        <View className="mt-6">
          <HomeThemeRow onThemePress={onThemePress} />
        </View>
        <View className="min-h-8" style={{ flex: 1 }} />
        <HomeActions onStartChatting={onStartChatting} {...actions} />
        <View style={{ flex: 1 }} />
      </ScrollView>
      <BottomNav active="home" />
    </View>
  );
}
