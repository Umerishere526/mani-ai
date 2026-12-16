// ABOUTME: The conversation open in Chat, kept in the device's storage, so leaving Chat or closing the app and coming
// ABOUTME: back resumes it; a new chat or signing out forgets it, so signing back in opens a fresh chat (Manasa, 2026-12-16).

export const OPEN_CONVERSATION_KEY = '@mani/open_conversation';

/** Where the open conversation is kept: AsyncStorage on the device. */
export interface ConversationStorage {
  getItem(key: string): Promise<string | null>;
  setItem(key: string, value: string): Promise<void>;
  removeItem(key: string): Promise<void>;
}

interface Open {
  userId: string;
  threadId: string;
}

function parse(stored: string | null): Open | null {
  try {
    const value = stored === null ? null : JSON.parse(stored);
    return typeof value?.userId === 'string' && typeof value?.threadId === 'string' ? value : null;
  } catch {
    return null;
  }
}

export function createOpenConversation(storage: ConversationStorage) {
  let open: Open | null = null;

  return {
    /** Reads what the device kept from before the app was last closed; the launch waits for it. */
    async load(): Promise<void> {
      try {
        open = parse(await storage.getItem(OPEN_CONVERSATION_KEY));
      } catch {
        open = null;
      }
    },
    /** Records the thread open in Chat for `userId`; null forgets it (a new chat is waiting for its style). */
    remember(userId: string, threadId: string | null): void {
      open = threadId === null ? null : { userId, threadId };
      const saved = open === null ? storage.removeItem(OPEN_CONVERSATION_KEY) : storage.setItem(OPEN_CONVERSATION_KEY, JSON.stringify(open));
      // Chat still works if the device cannot keep it; only reopening the app would start fresh.
      saved.catch(() => undefined);
    },
    /** Forgets the open conversation whoever it was for, as signing out does. */
    forget(): void {
      open = null;
      storage.removeItem(OPEN_CONVERSATION_KEY).catch(() => undefined);
    },
    /** The thread Chat reopens for `userId`, if one is open for them. */
    resumeFor(userId: string | null): string | undefined {
      return open !== null && open.userId === userId ? open.threadId : undefined;
    },
  };
}
