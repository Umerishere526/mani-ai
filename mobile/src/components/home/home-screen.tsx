// ABOUTME: Home with its data: the greeting by name (a first greeting until any conversation exists), today's exercise
// ABOUTME: in the Daily Practice rotation (GET /v1/exercises/home), the latest favourite and the most recent exercise.

import { useEffect, useState } from 'react';
import { router } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { useFavorites } from '@/hooks/useFavorites';
import { useSession } from '@/hooks/useSession';
import { earlyOr } from '@/lib/api/early-loads';
import { useLoad } from '@/hooks/useLoad';
import { useRecentExercises } from '@/hooks/useRecentExercises';
import { getExercises, getHomeExercises } from '@/lib/api/exercises';
import { listThreads } from '@/lib/api/threads';
import { dailyPractice } from '@/lib/home/daily-practice';
import { firstDailyPracticeDay } from '@/lib/home/daily-practice-store';
import { greeting } from '@/lib/home/greeting';
import { inOrder } from '@/lib/library-lists';
import { useOnboarding } from '@/providers';
import { HomeScreenContent } from './home-screen-content';

export function HomeScreen() {
  const { nickname, hasChatted: chattedAtLaunch } = useOnboarding();
  const userId = useSession().session?.user?.id ?? '';
  const home = useLoad('home', () => earlyOr(`home:${userId}`, getHomeExercises));
  const threads = useLoad('threads', listThreads);
  const catalog = useLoad('catalog', () => earlyOr(`catalog:${userId}`, getExercises));
  const favorites = useFavorites();
  const recent = useRecentExercises();
  // The profile read at launch decides the greeting from the first frame; the thread list catches a first conversation
  // had since then.
  const hasChatted = chattedAtLaunch || (threads.data?.threads?.length ?? 0) > 0;
  const [firstDay, setFirstDay] = useState<number | null>(null);
  useEffect(() => {
    firstDailyPracticeDay(new Date()).then(setFirstDay);
  }, []);
  const daily = firstDay === null ? null : dailyPractice(home.data ?? [], new Date(), firstDay);
  // The cards show with the names under them: at launch these loaded during the breath; after signing in there is no
  // breath, so the cards wait for them (Manasa, 2026-12-16).
  const settled = (load: { data: unknown; failed: boolean }) => load.data !== null || load.failed;
  const cardsReady = firstDay !== null && settled(home) && settled(catalog) && favorites.loaded && recent.loaded;
  // Favourites are kept in the order they were added and recent ones newest first.
  const latestFavorite = inOrder(favorites.ids, catalog.data ?? []).at(-1);
  const latestRecent = inOrder(recent.ids, catalog.data ?? [])[0];

  const startChat = (opener?: string) =>
    router.push({ pathname: '/chat', params: opener ? { requestNewThread: 'true', opener } : { requestNewThread: 'true' } });

  return (
    <>
      <HomeScreenContent
        greeting={greeting(nickname, hasChatted)}
        cardsReady={cardsReady}
        dailyPracticeTitle={daily?.title}
        favoriteTitle={latestFavorite?.title}
        recentTitle={latestRecent?.title}
        onThemePress={startChat}
        onStartChatting={() => startChat()}
        onExploreLibrary={() => router.push('/exercises')}
        onDailyPractice={() => (daily ? router.push(`/exercises/player/${daily.id}`) : router.push('/exercises'))}
        onFavorites={() => router.push({ pathname: '/exercises', params: { favorites: '1' } })}
        onRecentlyUsed={() => router.push({ pathname: '/exercises', params: { recent: '1' } })}
      />
      <StatusBar style="light" />
    </>
  );
}
