// ABOUTME: Membership in three stages on one route: how the person accesses mani, then the individual plans or
// ABOUTME: the organization access code. The back chevron steps back a stage before leaving the screen.

import { useState } from 'react';
import { AccessCodeStage, AccessStage, PlansStage } from '@/components/onboarding/membership';
import { stageAfterAccess, type MembershipStage } from '@/lib/onboarding/membership';

export default function MembershipScreen() {
  const [stage, setStage] = useState<MembershipStage>('access');
  const backToAccess = () => setStage('access');

  if (stage === 'plans') return <PlansStage onBack={backToAccess} />;
  if (stage === 'code') return <AccessCodeStage onBack={backToAccess} />;
  return <AccessStage onContinue={(access) => setStage(stageAfterAccess(access))} />;
}
