// ABOUTME: Types for the admin Chats section — user conversation threads and messages.
// ABOUTME: The shapes the backend's /v1/admin/threads endpoints return, in camelCase.

/** Why an admin may open a conversation; the backend refuses a read for any purpose that does not hold. */
export type ReadPurpose = "test_review" | "safety_alert" | "support_request";

export interface AdminThread {
  id: string;
  userId: string;
  userEmail: string | null;
  userNickname: string | null;
  /** Null until the conversation is opened, unless `openFor` names a purpose. */
  title: string | null;
  /** The purposes the conversation can be opened for without a support request. */
  openFor: ReadPurpose[];
  createdAt: string;
  lastMessageAt: string;
  messageCount: number;
  crisisDetected: boolean;
}

export interface AdminMessage {
  id: string;
  role: "user" | "mani";
  content: string;
  createdAt: string;
}

export interface AdminThreadPage {
  threads: AdminThread[];
  nextCursor: string | null;
}
