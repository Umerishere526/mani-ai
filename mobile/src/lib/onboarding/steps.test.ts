// ABOUTME: Holds the client's progress-bar rules: no bar before Verify Your Age, We Care and Terms at the same
// ABOUTME: level as the age screen, full on Create an Account, and We Care is a detour that goes nowhere forward.

import { nextRoute, progressOf } from './steps';

describe('progressOf', () => {
  it('shows no bar on the breathing and Meet mani screens', () => {
    expect(progressOf('/(onboarding)/breath')).toBeNull();
    expect(progressOf('/(onboarding)/meet')).toBeNull();
  });

  it('keeps We Care and Terms at the age screen level and fills on the last screen', () => {
    expect(progressOf('/(onboarding)/we-care')).toBe(progressOf('/(onboarding)/age'));
    expect(progressOf('/(onboarding)/terms')).toBe(progressOf('/(onboarding)/age'));
    expect(progressOf('/(onboarding)/name')).toBeGreaterThan(progressOf('/(onboarding)/age') ?? 0);
    expect(progressOf('/(onboarding)/account')).toBe(1);
  });

  it('stays full on the sign-in and sign-up forms and on Welcome', () => {
    expect(progressOf('/sign-in')).toBe(1);
    expect(progressOf('/sign-up')).toBe(1);
    expect(progressOf('/welcome')).toBe(1);
  });
});

describe('nextRoute', () => {
  it('walks the sequence and stops after the last screen', () => {
    expect(nextRoute('/(onboarding)/meet')).toBe('/(onboarding)/age');
    expect(nextRoute('/(onboarding)/account')).toBeNull();
  });
});
