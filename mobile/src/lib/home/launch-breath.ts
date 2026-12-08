// ABOUTME: Where Home sends the person before showing itself: Welcome right after onboarding, and the breathing screen
// ABOUTME: once per launch for someone already signed in and onboarded when the app opened (lookbook screens 19 and 20).

export type HomeDetour = '/welcome' | '/breathe' | null;

export function createLaunchBreath() {
  /** Null until the launch's first settled session is known, then whether that launch owes a breath. */
  let breathOwed: boolean | null = null;

  return {
    /** Records whether the person was signed in and onboarded when the app opened. Only the first call counts. */
    noteLaunch(isReturning: boolean): void {
      breathOwed ??= isReturning;
    },
    /** Marks the launch's breath as taken, so Home shows itself from now on. */
    finishLaunchBreath(): void {
      breathOwed = false;
    },
    homeDetour(justOnboarded: boolean): HomeDetour {
      if (justOnboarded) return '/welcome';
      return breathOwed === true ? '/breathe' : null;
    },
  };
}

/** This launch's record: the module lives as long as the app's JavaScript does. */
export const launchBreath = createLaunchBreath();
