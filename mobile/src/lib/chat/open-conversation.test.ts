// ABOUTME: Chat reopens the conversation that was open for the same person, never one belonging to someone else, and
// ABOUTME: nothing once a new chat was started.

import { createOpenConversation } from './open-conversation';

describe('openConversation', () => {
  it('reopens the conversation that was open for them', () => {
    const open = createOpenConversation();
    open.remember('alice', 'thread-1');
    expect(open.resumeFor('alice')).toBe('thread-1');
  });

  it('never reopens it for another person signed in on the phone', () => {
    const open = createOpenConversation();
    open.remember('alice', 'thread-1');
    expect(open.resumeFor('bob')).toBeUndefined();
  });

  it('reopens nothing once they start a new chat', () => {
    const open = createOpenConversation();
    open.remember('alice', 'thread-1');
    open.remember('alice', null);
    expect(open.resumeFor('alice')).toBeUndefined();
  });
});
