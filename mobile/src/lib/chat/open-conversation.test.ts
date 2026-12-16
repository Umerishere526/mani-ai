// ABOUTME: Chat reopens the conversation that was open for the same person, also after the app was closed, never one
// ABOUTME: belonging to someone else, and nothing once a new chat was started or they signed out.

import { createOpenConversation, type ConversationStorage } from './open-conversation';

/** The device's storage, kept in memory: what one launch writes, the next one reads. */
function deviceStorage(): ConversationStorage {
  const kept = new Map<string, string>();
  return {
    getItem: async (key) => kept.get(key) ?? null,
    setItem: async (key, value) => void kept.set(key, value),
    removeItem: async (key) => void kept.delete(key),
  };
}

describe('openConversation', () => {
  it('reopens the conversation that was open for them', () => {
    const open = createOpenConversation(deviceStorage());
    open.remember('alice', 'thread-1');
    expect(open.resumeFor('alice')).toBe('thread-1');
  });

  it('reopens it after the app was closed and opened again', async () => {
    const storage = deviceStorage();
    createOpenConversation(storage).remember('alice', 'thread-1');
    await Promise.resolve();
    const relaunched = createOpenConversation(storage);
    await relaunched.load();
    expect(relaunched.resumeFor('alice')).toBe('thread-1');
  });

  it('never reopens it for another person signed in on the phone', () => {
    const open = createOpenConversation(deviceStorage());
    open.remember('alice', 'thread-1');
    expect(open.resumeFor('bob')).toBeUndefined();
  });

  it('reopens nothing once they start a new chat, after a relaunch too', async () => {
    const storage = deviceStorage();
    const open = createOpenConversation(storage);
    open.remember('alice', 'thread-1');
    open.remember('alice', null);
    expect(open.resumeFor('alice')).toBeUndefined();
    await Promise.resolve();
    const relaunched = createOpenConversation(storage);
    await relaunched.load();
    expect(relaunched.resumeFor('alice')).toBeUndefined();
  });

  it('opens a fresh chat when they sign back in, after a relaunch too (Manasa, 2026-12-16)', async () => {
    const storage = deviceStorage();
    const open = createOpenConversation(storage);
    open.remember('alice', 'thread-1');
    open.forget();
    expect(open.resumeFor('alice')).toBeUndefined();
    await Promise.resolve();
    const relaunched = createOpenConversation(storage);
    await relaunched.load();
    expect(relaunched.resumeFor('alice')).toBeUndefined();
  });
});
