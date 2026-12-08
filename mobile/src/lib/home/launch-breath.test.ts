// ABOUTME: Holds the returning-user rule: someone signed in when the app opened breathes once before Home, someone who
// ABOUTME: just onboarded sees Welcome instead, and a launch that began signed out never owes a breath.

import { createLaunchBreath } from './launch-breath';

describe('homeDetour', () => {
  it('sends a returning person to breathe once, then straight to Home', () => {
    const launch = createLaunchBreath();
    launch.noteLaunch(true);
    expect(launch.homeDetour(false)).toBe('/breathe');
    launch.finishLaunchBreath();
    expect(launch.homeDetour(false)).toBeNull();
  });

  it('keeps the first launch state: signing in later in a signed-out launch owes no breath', () => {
    const launch = createLaunchBreath();
    launch.noteLaunch(false);
    launch.noteLaunch(true);
    expect(launch.homeDetour(false)).toBeNull();
  });

  it('shows Welcome right after onboarding', () => {
    const launch = createLaunchBreath();
    launch.noteLaunch(false);
    expect(launch.homeDetour(true)).toBe('/welcome');
  });

  it('owes nothing before the launch is known', () => {
    expect(createLaunchBreath().homeDetour(false)).toBeNull();
  });
});
