// ABOUTME: The conversation open in Chat, remembered while the app runs, so leaving Chat and coming back resumes it;
// ABOUTME: a relaunch, a new chat or another person signing in starts fresh (Manasa, 2026-12-15).

export function createOpenConversation() {
  let open: { userId: string; threadId: string } | null = null;

  return {
    /** Records the thread open in Chat for `userId`; null forgets it (a new chat is waiting for its style). */
    remember(userId: string, threadId: string | null): void {
      open = threadId === null ? null : { userId, threadId };
    },
    /** The thread Chat reopens for `userId`, if one is open for them. */
    resumeFor(userId: string | null): string | undefined {
      return open !== null && open.userId === userId ? open.threadId : undefined;
    },
  };
}

/** This launch's record: the module lives as long as the app's JavaScript does. */
export const openConversation = createOpenConversation();
