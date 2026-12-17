// ABOUTME: Chat comes back to the conversation left open, a new one waiting on its first reply too, takes a reply that
// ABOUTME: arrived while it was closed, and opens fresh after signing out or once the app is started again.

import type { Message } from '@/types/chat';
import { createOpenConversation } from './open-conversation';

const firstMessage: Message = { id: 'm-1', threadId: '', role: 'user', content: 'I keep putting things off', createdAt: '2026-12-16T10:00:00Z' };
const reply: Message = { id: 'r-1', threadId: 'thread-1', role: 'mani', content: 'What gets put off first?', createdAt: '2026-12-16T10:00:04Z' };

/** A new chat with its style chosen and its first message on the way, as the person leaves Chat for Home. */
function leftWaitingOnFirstReply() {
  const open = createOpenConversation();
  open.dispatch({ type: 'styleChosen', style: 'directive', opening: [] });
  open.dispatch({ type: 'sendStarted', pending: { content: firstMessage.content, clientMessageId: 'm-1' }, message: firstMessage });
  return open;
}

describe('openConversation', () => {
  it('keeps a new chat and its message on the way for when they come back to Chat', () => {
    const open = leftWaitingOnFirstReply();
    expect(open.get().style).toBe('directive');
    expect(open.get().messages).toEqual([firstMessage]);
    expect(open.get().sending?.clientMessageId).toBe('m-1');
  });

  it('takes the reply that arrived while Chat was closed, and tells the Chat on screen', () => {
    const open = leftWaitingOnFirstReply();
    const heard = jest.fn();
    open.subscribe(heard);
    open.dispatch({ type: 'replied', clientMessageId: 'm-1', threadId: 'thread-1', reply });
    expect(open.get().threadId).toBe('thread-1');
    expect(open.get().messages).toEqual([firstMessage, reply]);
    expect(heard).toHaveBeenCalledTimes(1);
  });

  it('opens a fresh chat after they sign out', () => {
    const open = leftWaitingOnFirstReply();
    open.forget();
    expect(open.get()).toEqual(createOpenConversation().get());
  });

  it('starts every launch of the app with a fresh chat', () => {
    leftWaitingOnFirstReply();
    const relaunched = createOpenConversation().get();
    expect(relaunched.threadId).toBeNull();
    expect(relaunched.style).toBeNull();
    expect(relaunched.messages).toEqual([]);
  });
});
