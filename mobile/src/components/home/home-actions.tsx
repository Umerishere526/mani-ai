// ABOUTME: The Home screen's capsules: Start Chatting, Explore Library, Daily Practice naming today's exercise,
// ABOUTME: then My Favorites and Recently Used side by side.

import { View } from 'react-native';
import en from '@/dictionaries/en.json';
import { CapsuleButton } from '@/components/onboarding';

export interface HomeActionsProps {
  /** Today's exercise's title, once the home exercises have loaded. */
  dailyPracticeTitle?: string | null;
  onStartChatting: () => void;
  onExploreLibrary: () => void;
  onDailyPractice: () => void;
  onFavorites: () => void;
  onRecentlyUsed: () => void;
}

export function HomeActions({
  dailyPracticeTitle,
  onStartChatting,
  onExploreLibrary,
  onDailyPractice,
  onFavorites,
  onRecentlyUsed,
}: HomeActionsProps) {
  return (
    <View className="gap-3">
      <CapsuleButton shape="card" label={en.home.startChatting} onPress={onStartChatting} />
      <CapsuleButton shape="card" label={en.home.exploreLibrary} onPress={onExploreLibrary} />
      <CapsuleButton shape="card" label={en.home.dailyPractice} detail={dailyPracticeTitle ?? undefined} onPress={onDailyPractice} />
      <View className="flex-row gap-3">
        <CapsuleButton shape="card" label={en.home.myFavorites} onPress={onFavorites} className="flex-1 px-3" />
        <CapsuleButton shape="card" label={en.home.recentlyUsed} onPress={onRecentlyUsed} className="flex-1 px-3" />
      </View>
    </View>
  );
}
