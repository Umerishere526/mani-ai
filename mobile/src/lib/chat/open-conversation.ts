// ABOUTME: The conversation open in Chat, held in memory outside the screen, so switching tabs or briefly backgrounding
// ABOUTME: the app keeps it and a reply still lands while Chat is closed; a force-closed app opens a fresh chat (Manasa, 2026-12-16).

import { chatReducer, initialChatState, type ChatAction, type ChatState } from './chat-reducer';

export function createOpenConversation() {
  let state: ChatState = initialChatState(null);
  const listeners = new Set<() => void>();

  const dispatch = (action: ChatAction): void => {
    const next = chatReducer(state, action);
    if (next === state) return;
    state = next;
    listeners.forEach((listener) => listener());
  };

  return {
    /** The open conversation as it stands; the same object until something in it changes. */
    get: (): ChatState => state,
    /** Calls `listener` after every change; returns the call that stops it. */
    subscribe(listener: () => void): () => void {
      listeners.add(listener);
      return () => {
        listeners.delete(listener);
      };
    },
    dispatch,
    /** Closes the open conversation, as signing out does, so signing back in opens a fresh chat. */
    forget: (): void => dispatch({ type: 'reset', threadId: null }),
  };
}

export const openConversation = createOpenConversation();
