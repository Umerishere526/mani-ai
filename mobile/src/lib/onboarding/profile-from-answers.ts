// ABOUTME: Turns the answers onboarding collected before sign-up into the PUT /v1/profile body: only the answers
// ABOUTME: the profile has a field for, and only those that were given, so an unanswered question keeps its stored value.

import en from '@/dictionaries/en.json';
import type { ProfileIn } from '@/types/api';
import type { OnboardingAnswers } from '@/types/onboarding';

export function profileFromAnswers(answers: OnboardingAnswers): ProfileIn {
  const profile: ProfileIn = {};
  const nickname = answers?.nickname?.trim() ?? '';
  if (nickname !== '') profile.nickname = nickname;
  if (answers?.style) profile.support_style = answers.style;
  if (answers?.ageBracket) profile.age_bracket = answers.ageBracket;
  // Topics are free text the model reads, so the English labels go, not the keys.
  if (answers?.focusAreas?.length) profile.topics = answers.focusAreas.map((area) => en.onboarding.focus.areas[area]);
  if (answers?.feeling) profile.feeling = answers.feeling;
  if (answers?.access) profile.membership_access = answers.access;
  return profile;
}
