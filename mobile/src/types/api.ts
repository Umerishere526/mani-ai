// ABOUTME: Backend request and response bodies the app sends and reads, mirroring
// ABOUTME: backend/mani/models/api.py by structure for the routes the app calls.

import type { ConversationStyle } from './chat';
import type { Feeling, MembershipAccess } from './onboarding';

export interface ProfileOut {
  nickname: string | null;
  topics: string[];
  support_style: ConversationStyle | null;
  age_bracket: string | null;
  feeling: Feeling | null;
  membership_access: MembershipAccess | null;
  chat_paused_from: string | null;
  chat_paused_until: string | null;
  has_chatted: boolean;
}

/** A legal document in force: the version a person accepts and the public address it is read at. */
export interface LegalDocument {
  document: 'terms' | 'privacy';
  version: string;
  url: string;
}

/** The version of a document a person accepted. */
export type DocumentAcceptance = Pick<LegalDocument, 'document' | 'version'>;

// Partial by design: a field left out keeps its stored value.
export interface ProfileIn {
  nickname?: string;
  topics?: string[];
  support_style?: ConversationStyle;
  age_bracket?: string;
  feeling?: Feeling;
  membership_access?: MembershipAccess;
}

export interface ExerciseOut {
  id: string;
  title: string;
  subtitle: string | null;
  description: string;
  type: string | null;
  category: string;
  subcategory: string | null;
  duration_minutes: number | null;
  recorded: boolean;
  audio_url: string | null;
}

export interface TopicOut {
  id: string;
  title: string;
  blurb: string;
  recorded_count: number;
}
