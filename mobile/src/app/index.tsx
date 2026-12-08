// ABOUTME: Home screen route — greets the person by name (a first greeting until any conversation exists), offers
// ABOUTME: the themes to chat about, chat, the library, today's exercise (GET /v1/exercises/home) and their lists.

import { router } from "expo-router";
import { StatusBar } from "expo-status-bar";
import { HomeScreenContent } from "@/components/home";
import { useLoad } from "@/hooks/useLoad";
import { getHomeExercises } from "@/lib/api/exercises";
import { listThreads } from "@/lib/api/threads";
import { greeting } from "@/lib/home/greeting";
import { useOnboarding } from "@/providers";

export default function Index() {
  const { nickname } = useOnboarding();
  const home = useLoad("home", getHomeExercises);
  const threads = useLoad("threads", listThreads);
  const hasChatted = (threads.data?.threads?.length ?? 0) > 0;
  const daily = home.data?.[0] ?? null;

  const startChat = (opener?: string) =>
    router.push({ pathname: "/chat", params: opener ? { requestNewThread: "true", opener } : { requestNewThread: "true" } });

  return (
    <>
      <HomeScreenContent
        greeting={greeting(nickname, hasChatted)}
        greetingKnown={threads.data !== null || threads.failed}
        dailyPracticeTitle={daily?.title}
        onThemePress={startChat}
        onStartChatting={() => startChat()}
        onExploreLibrary={() => router.push("/exercises")}
        onDailyPractice={() => (daily ? router.push(`/exercises/player/${daily.id}`) : router.push("/exercises"))}
        onFavorites={() => router.push({ pathname: "/exercises", params: { favorites: "1" } })}
        onRecentlyUsed={() => router.push({ pathname: "/exercises", params: { recent: "1" } })}
      />
      <StatusBar style="light" />
    </>
  );
}
