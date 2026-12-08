// ABOUTME: Holds the client's age gate: only an under-18 answer leaves the sequence for We Care; every adult
// ABOUTME: bracket goes straight to Terms & Privacy.

import { AGE_BRACKETS, routeAfterAge } from './age';

describe('routeAfterAge', () => {
  it('sends under 18 to We Care', () => {
    expect(routeAfterAge('under18')).toBe('/(onboarding)/we-care');
  });

  it('sends every adult bracket to Terms & Privacy', () => {
    for (const bracket of AGE_BRACKETS.filter((b) => b !== 'under18')) {
      expect(routeAfterAge(bracket)).toBe('/(onboarding)/terms');
    }
  });
});
