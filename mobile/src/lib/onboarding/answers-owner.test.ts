// ABOUTME: Tests whose the onboarding answers on a device are: the account they were marked for at sign-up,
// ABOUTME: and never whoever signs in next.

import { EMPTY_ANSWERS } from '@/types/onboarding';
import { answersAreFor } from './answers-owner';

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
