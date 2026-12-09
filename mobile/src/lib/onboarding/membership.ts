// ABOUTME: The membership screen's stages (Phase 2 lookbook, Part One): choosing how to access mani, then either
// ABOUTME: the individual plans or the organization access code, decided by the access the person chose.

import type { MembershipAccess } from '@/types/onboarding';

export const MEMBERSHIP_ROUTE = '/(onboarding)/membership';

export type MembershipStage = 'access' | 'plans' | 'code';

/** The stage that follows Choose Your Access: plans for an individual, the access code for employer access. */
export function stageAfterAccess(access: MembershipAccess): MembershipStage {
  return access === 'employer' ? 'code' : 'plans';
}
