// ABOUTME: Tests whose the onboarding answers on a device are: the account they were marked for at sign-up,
// ABOUTME: and never whoever signs in next.

import { EMPTY_ANSWERS } from '@/types/onboarding';
import { answersAreFor, FIRST_ACCOUNT, withOwner } from './answers-owner';

const answers = { ...EMPTY_ANSWERS, nickname: 'Sam', accountEmail: 'Sam@Example.com ' };

describe('answersAreFor', () => {
  it('gives the answers to the account whose email they were marked with', () => {
    expect(answersAreFor(answers, 'sam@example.com')).toBe(true);
  });

  it('keeps them from any other account, and from everyone when nobody was marked', () => {
    expect(answersAreFor(answers, 'alex@example.com')).toBe(false);
    expect(answersAreFor(answers, null)).toBe(false);
    expect(answersAreFor({ ...answers, accountEmail: '' }, 'sam@example.com')).toBe(false);
    expect(answersAreFor({ ...answers, accountEmail: '' }, '')).toBe(false);
  });
});

describe('answers the device held with no owner recorded', () => {
  it('go to the first account to sign in, and to nobody while signed out', () => {
    const held = { ...EMPTY_ANSWERS, ...withOwner({ nickname: 'Sam' }) };
    expect(held.accountEmail).toBe(FIRST_ACCOUNT);
    expect(answersAreFor(held, 'sam@example.com')).toBe(true);
    expect(answersAreFor(held, null)).toBe(false);
  });

  it('are told apart from answers given since, which record an owner even when it is nobody', () => {
    expect(withOwner({ nickname: 'Sam', accountEmail: '' }).accountEmail).toBe('');
    expect(withOwner({ nickname: 'Sam', accountEmail: 'sam@example.com' }).accountEmail).toBe('sam@example.com');
  });
});
