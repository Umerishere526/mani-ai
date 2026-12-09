// ABOUTME: The Home greeting names the person and tells a first visit from a return by whether they have chatted.
// ABOUTME: A missing or blank nickname drops the name rather than greeting an empty string.

import { greeting } from './greeting';

describe('greeting', () => {
  it('says hi to someone who has never chatted', () => {
    expect(greeting('Manasa', false)).toBe('Hi Manasa');
  });

  it('welcomes back someone with a conversation', () => {
    expect(greeting('Manasa', true)).toBe('Welcome back, Manasa');
  });

  it('stands alone without a nickname', () => {
    expect(greeting(null, false)).toBe('Hi there');
    expect(greeting('  ', true)).toBe('Welcome back');
  });
});
