// ABOUTME: The Home screen's frame: the plain mani green, the top bar, then the greeting, the themes row and the capsules
// ABOUTME: together as one block, and the bottom navigation; the route decides the greeting and loads today's exercise.

import { useState } from 'react';
import { ScrollView, View } from 'react-native';
import Animated, { FadeIn } from 'react-native-reanimated';
import { AppHeader, BottomNav } from '@/components/shared';
import { HomeActions, type HomeActionsProps } from './home-actions';
import { HomeGreeting } from './home-greeting';
import { HomeThemeRow } from './home-theme-row';

const CARDS_FADE_MS = 250;

export interface HomeScreenContentProps extends HomeActionsProps {
  greeting: string;
  /** Whether the cards' names have loaded, so each card shows with its name under it. */
  cardsReady: boolean;
  onThemePress: (theme: string) => void;
}

export function HomeScreenContent({ greeting, cardsReady, onThemePress, onStartChatting, ...actions }: HomeScreenContentProps) {
  // Ready on the first frame, as at launch, the cards are simply there; otherwise they fade in once ready.
  const [readyAtOpen] = useState(cardsReady);
  return (
    <View className="flex-1 bg-primary-900">
      <AppHeader transparent onNewChatPress={onStartChatting} />
      {/* The greeting, the themes and the capsules read as one block, as Lolly asked, with room under the top bar so the
          screen is not top-heavy (Manasa, 2026-12-12). */}
      <ScrollView className="flex-1" contentContainerClassName="px-5 pb-6 pt-10" showsVerticalScrollIndicator={false}>
        <HomeGreeting text={greeting} />
        <View className="mt-8">
          <HomeThemeRow onThemePress={onThemePress} />
        </View>
        {cardsReady ? (
          <Animated.View className="mt-10" entering={readyAtOpen ? undefined : FadeIn.duration(CARDS_FADE_MS)}>
            <HomeActions onStartChatting={onStartChatting} {...actions} />
          </Animated.View>
        ) : null}
      </ScrollView>
      <BottomNav active="home" />
    </View>
  );
}
