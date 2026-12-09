// ABOUTME: The Home screen's frame: the green with its upper glow, the top bar, the greeting, the themes row, the
// ABOUTME: capsules and the bottom navigation; the route decides the greeting and loads today's exercise.

import { ScrollView, View } from 'react-native';
import { AppHeader, BottomNav, ScreenBackground } from '@/components/shared';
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
      <ScreenBackground glow="upper" />
      <AppHeader transparent onNewChatPress={onStartChatting} />
      <ScrollView className="flex-1" contentContainerClassName="px-5 pb-6 pt-2" showsVerticalScrollIndicator={false}>
        <HomeGreeting text={greeting} known={greetingKnown} />
        <View className="mt-6">
          <HomeThemeRow onThemePress={onThemePress} />
        </View>
        <View className="mt-8">
          <HomeActions onStartChatting={onStartChatting} {...actions} />
        </View>
      </ScrollView>
      <BottomNav active="home" />
    </View>
  );
}
