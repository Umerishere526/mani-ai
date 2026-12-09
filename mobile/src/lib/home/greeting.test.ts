// ABOUTME: The Home greeting names the person, on its own line on a return, and tells a first visit from a return by chats.
// ABOUTME: A missing or blank nickname drops the name rather than greeting an empty string.

import { greeting } from './greeting';

describe('greeting', () => {
  it('says hi to someone who has never chatted', () => {
    expect(greeting('Manasa', false)).toBe('Hi Manasa');
  });

  it('welcomes back someone with a conversation', () => {
    expect(greeting('Manasa', true)).toBe('Welcome back,\nManasa');
  });

  it('stands alone without a nickname', () => {
    expect(greeting(null, false)).toBe('Hi there');
    expect(greeting('  ', true)).toBe('Welcome back');
  });
});
