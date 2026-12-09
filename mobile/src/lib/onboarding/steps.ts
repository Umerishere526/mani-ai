// ABOUTME: The onboarding screens in the client's order and how far along the progress bar each one sits
// ABOUTME: (Phase 2 lookbook, Part One): the bar starts at Verify Your Age and is full on Create an Account.

export const ONBOARDING_ROUTES = [
  '/(onboarding)/breath',
  '/(onboarding)/meet',
  '/(onboarding)/age',
  '/(onboarding)/we-care',
  '/(onboarding)/terms',
  '/(onboarding)/name',
  '/(onboarding)/feeling',
  '/(onboarding)/focus',
  '/(onboarding)/personal-focus',
  '/(onboarding)/how-helps',
  '/(onboarding)/style',
  '/(onboarding)/notifications',
  '/(onboarding)/membership',
  '/(onboarding)/account',
] as const;

export type OnboardingRoute = (typeof ONBOARDING_ROUTES)[number];

/** Screens outside the onboarding stack that wear its frame: the sign-in and sign-up forms, Welcome and the
 * returning person's breath. */
export type FramedRoute = OnboardingRoute | '/sign-in' | '/sign-up' | '/welcome' | '/breathe';

// The step each screen counts as. We Care and Terms stay at Verify Your Age's level, as the lookbook asks:
// the person has not advanced beyond age verification on either. Signing in or up is an alternative to Create an
// Account, and Welcome is the final screen, so the bar stays full on all three.
const STEP_OF: Record<FramedRoute, number | null> = {
  '/(onboarding)/breath': null,
  '/(onboarding)/meet': null,
  '/(onboarding)/age': 1,
  '/(onboarding)/we-care': 1,
  '/(onboarding)/terms': 1,
  '/(onboarding)/name': 2,
  '/(onboarding)/feeling': 3,
  '/(onboarding)/focus': 4,
  '/(onboarding)/personal-focus': 5,
  '/(onboarding)/how-helps': 6,
  '/(onboarding)/style': 7,
  '/(onboarding)/notifications': 8,
  '/(onboarding)/membership': 9,
  '/(onboarding)/account': 10,
  '/sign-in': 10,
  '/sign-up': 10,
  '/welcome': 10,
  '/breathe': null,
};

const LAST_STEP = 10;

/** How full the progress bar is on a screen, 0 to 1; null on the screens before the bar appears. */
export function progressOf(route: FramedRoute): number | null {
  const step = STEP_OF[route];
  return step === null ? null : step / LAST_STEP;
}

/** The screen after this one in the sequence; null after the last. */
export function nextRoute(route: OnboardingRoute): OnboardingRoute | null {
  const index = ONBOARDING_ROUTES.indexOf(route);
  return ONBOARDING_ROUTES[index + 1] ?? null;
}
