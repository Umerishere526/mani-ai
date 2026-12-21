// ABOUTME: Types for the admin Crisis events section — one flagged moment in a conversation.
// ABOUTME: The shape the backend's /v1/admin/crisis-events endpoint returns, in camelCase.

export interface CrisisEvent {
  id: string;
  /** Null once the conversation is deleted; the alert stays for review without it. */
  threadId: string | null;
  userId: string;
  reason: string;
  detectedAt: string;
  // The kind of danger (a backend danger row), and whether it is new, an escalation or continuing; null on events
  // recorded before these were kept.
  dangerKind: string | null;
  occurrence: string | null;
  // The number the person was shown ("911" or "988"), or null when none was.
  resourceShown: string | null;
  restricted: boolean;
  restrictionActive: boolean;
  reassessed: boolean;
  resolution: string | null;
  resolvedAt: string | null;
}
