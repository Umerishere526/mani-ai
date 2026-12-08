// ABOUTME: Renders the global overlays (nav menu, crisis support drawer, crisis screen) above the
// ABOUTME: route stack. Lives in the root layout so any screen can trigger them.

import { router } from 'expo-router';
import { ChatDrawer } from '@/components/chat';
import { CrisisDrawer, CrisisScreen } from '@/components/crisis';
import { useDrawer } from '@/providers';
import { useThreadList } from '@/hooks/useThreadList';

export function GlobalDrawer() {
  const { isDrawerVisible, isCrisisDrawerVisible, closeDrawer, closeCrisisDrawer } = useDrawer();
  const threads = useThreadList(isDrawerVisible);

  return (
    <>
      <ChatDrawer
        visible={isDrawerVisible}
        threads={threads}
        onClose={closeDrawer}
        onNewChat={() => router.push({ pathname: '/chat', params: { requestNewThread: 'true' } })}
        onNavigate={(href) => router.push(href)}
        onThreadPress={(threadId) => router.push({ pathname: '/chat', params: { threadId } })}
      />
      <CrisisDrawer visible={isCrisisDrawerVisible} onClose={closeCrisisDrawer} />
      <CrisisScreen />
    </>
  );
}
