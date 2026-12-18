// ABOUTME: Whether the answers kept on the device were given for the account now signed in, by the email they were
// ABOUTME: marked with at sign-up; answers nobody marked belong to no account and never reach a profile unasked.

import type { OnboardingAnswers } from '@/types/onboarding';

/** Marks answers the device held with no owner recorded at all, from before owners were recorded: someone part-way
 * through sign-up gave them, so the first account to sign in receives them. Never an email. */
export const FIRST_ACCOUNT = '*';

/** Stored answers as they are held from here on: ones with no owner field are marked for the first account. */
export function withOwner(stored: Partial<OnboardingAnswers>): Partial<OnboardingAnswers> {
  return 'accountEmail' in stored ? stored : { ...stored, accountEmail: FIRST_ACCOUNT };
}

export function answersAreFor(answers: OnboardingAnswers, email: string | null | undefined): boolean {
  const owner = answers?.accountEmail?.trim().toLowerCase() ?? '';
  const signedIn = email?.trim().toLowerCase() ?? '';
  return signedIn !== '' && (owner === signedIn || owner === FIRST_ACCOUNT);
}
