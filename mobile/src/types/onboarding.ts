// ABOUTME: What onboarding asks before an account exists (Phase 2 lookbook, Part One), kept on the device until
// ABOUTME: sign-up and then sent to /v1/profile where the profile has a field for it.

import type { DocumentAcceptance } from './api';
import type { ConversationStyle } from './chat';

export type AgeBracket = 'under18' | '18-24' | '25-34' | '35-44' | '45-54' | '55-64' | '65+';
export type Feeling = 'calm' | 'hopeful' | 'stressed' | 'worried' | 'overwhelmed' | 'frustrated' | 'drained' | 'unsure';
export type FocusArea =
  | 'sleep'
  | 'stress'
  | 'relationships'
  | 'worry'
  | 'anxiety'
  | 'boundaries'
  | 'burnout'
  | 'emotionalIntelligence'
  | 'habits'
  | 'workplace';
export type MembershipAccess = 'individual' | 'employer';
export type MembershipPlan = 'monthly' | 'annual' | 'trial';

export interface OnboardingAnswers {
  ageBracket: AgeBracket | null;
  acceptedTerms: boolean;
  /** The versions in force when I Accept was pressed, recorded on the account once it exists. */
  acceptedDocuments: DocumentAcceptance[];
  nickname: string;
  feeling: Feeling | null;
  focusAreas: FocusArea[];
  style: ConversationStyle | null;
  notifications: 'enabled' | 'notNow' | null;
  access: MembershipAccess | null;
  plan: MembershipPlan | null;
  accessCode: string;
  /** The email of the account these answers were given for: set at sign-up, or as a signed-in person answers. */
  accountEmail: string;
}

export const EMPTY_ANSWERS: OnboardingAnswers = {
  ageBracket: null,
  acceptedTerms: false,
  acceptedDocuments: [],
  nickname: '',
  feeling: null,
  focusAreas: [],
  style: null,
  notifications: null,
  access: null,
  plan: null,
  accessCode: '',
  accountEmail: '',
};
