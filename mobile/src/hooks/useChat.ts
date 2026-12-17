// ABOUTME: The conversation open in Chat against the backend: a thread named by the route, or the one left open, or the
// ABOUTME: opening (greeting and styles) for a new one, then sending. Reports each reply and failure for a crisis or a pause.

import { useLayoutEffect, useSyncExternalStore } from 'react';
import { randomUUID } from 'expo-crypto';
import { getMessages, getOpening } from '@/lib/api/threads';
import { hasStarted, messagesFromWire, openConversation, openingMessages } from '@/lib/chat';
import type { ConversationStyle } from '@/types/chat';
import { useChatSend, type ChatSendEvents } from './useChatSend';
import { useLoad } from './useLoad';

const { dispatch } = openConversation;

/** `initialThreadId` opens that thread; without one, Chat shows the conversation left open, which outlives the screen. */
export function useChat(initialThreadId: string | undefined, events: ChatSendEvents) {
  const state = useSyncExternalStore(openConversation.subscribe, openConversation.get, openConversation.get);
  const started = hasStarted(state);

  // Before the first paint, so a thread opened from the menu never shows the previous conversation for a frame.
  useLayoutEffect(() => {
    if (initialThreadId !== undefined && initialThreadId !== openConversation.get().threadId) {
      dispatch({ type: 'reset', threadId: initialThreadId });
    }
  }, [initialThreadId]);

  const thread = useLoad(
    initialThreadId ?? null,
    () => getMessages(initialThreadId ?? ''),
    (page) => initialThreadId && dispatch({ type: 'loaded', threadId: initialThreadId, messages: messagesFromWire(page.messages) }),
  );
  const opening = useLoad(started ? null : 'opening', getOpening);
  const { send, retry } = useChatSend(state, dispatch, events);

  const chooseStyle = (style: ConversationStyle) => {
    const messages = opening.data ? openingMessages(opening.data, style, randomUUID, new Date().toISOString()) : [];
    dispatch({ type: 'styleChosen', style, opening: messages });
  };

  const startNewThread = () => dispatch({ type: 'reset', threadId: null });

  return {
    state,
    started,
    opening: opening.data,
    loadFailed: thread.failed || opening.failed,
    reload: thread.failed ? thread.retry : opening.retry,
    chooseStyle,
    send,
    retry,
    startNewThread,
  };
}
