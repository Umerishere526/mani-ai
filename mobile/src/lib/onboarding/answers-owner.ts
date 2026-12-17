// ABOUTME: Whether the answers kept on the device were given for the account now signed in, by the email they were
// ABOUTME: marked with at sign-up; answers nobody marked belong to no account and never reach a profile unasked.

import type { OnboardingAnswers } from '@/types/onboarding';

export function answersAreFor(answers: OnboardingAnswers, email: string | null | undefined): boolean {
  const owner = answers?.accountEmail?.trim().toLowerCase() ?? '';
  return owner !== '' && owner === (email?.trim().toLowerCase() ?? '');
}
