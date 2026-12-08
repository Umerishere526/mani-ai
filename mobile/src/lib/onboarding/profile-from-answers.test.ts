// ABOUTME: Holds the mapping from onboarding answers to the profile body: every answered field lands under its
// ABOUTME: backend name, topics are the English labels, and an unanswered question sends nothing.

import { EMPTY_ANSWERS } from '@/types/onboarding';
import { profileFromAnswers } from './profile-from-answers';

describe('profileFromAnswers', () => {
  it('maps every answer to its profile field, with topics as the labels the model reads', () => {
    expect(
      profileFromAnswers({
        ...EMPTY_ANSWERS,
        nickname: '  Sam ',
        style: 'reflective',
        ageBracket: '25-34',
        focusAreas: ['sleep', 'workplace'],
        feeling: 'stressed',
        access: 'employer',
      }),
    ).toEqual({
      nickname: 'Sam',
      support_style: 'reflective',
      age_bracket: '25-34',
      topics: ['Sleep', 'Workplace Challenges'],
      feeling: 'stressed',
      membership_access: 'employer',
    });
  });

  it('leaves out what was not answered, including a blank nickname', () => {
    expect(profileFromAnswers({ ...EMPTY_ANSWERS, nickname: '   ', style: 'directive' })).toEqual({ support_style: 'directive' });
  });
});
