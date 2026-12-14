// ABOUTME: The Home screen's frame: the plain mani green, the top bar, then the greeting, the themes row and the capsules
// ABOUTME: together as one block, and the bottom navigation; the route decides the greeting and loads today's exercise.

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
      {/* The greeting, the themes and the capsules read as one block, as Lolly asked, with room under the top bar so the
          screen is not top-heavy (Manasa, 2026-12-12). */}
      <ScrollView className="flex-1" contentContainerClassName="px-5 pb-6 pt-8" showsVerticalScrollIndicator={false}>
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
