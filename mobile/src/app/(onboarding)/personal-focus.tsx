// ABOUTME: Onboarding's "Your Personal Focus", two questions on one route: what the person wants to achieve, then
// ABOUTME: what is within their control, the back chevron stepping back a question before leaving the screen.
// The choices stay on the screen; the profile has no field for them yet.

import { useState } from 'react';
import { CapsuleButton, OnboardingShell } from '@/components/onboarding';
import { CONTROL_OPTIONS, FocusStage, GOAL_OPTIONS, type Control, type Goal } from '@/components/onboarding/personal-focus';
import en from '@/dictionaries/en.json';
import { pushNextRoute } from '@/lib/onboarding/navigation';
import { toggle } from '@/lib/onboarding/selection';

const ROUTE = '/(onboarding)/personal-focus';

type Stage = 'goals' | 'controls';

export default function PersonalFocusScreen() {
  const [stage, setStage] = useState<Stage>('goals');
  const [goals, setGoals] = useState<Goal[]>([]);
  const [controls, setControls] = useState<Control[]>([]);
  const copy = en.onboarding.personalFocus;

  const canContinue = stage === 'goals' ? goals.length > 0 : controls.length > 0;

  const handleContinue = () => {
    if (!canContinue) return;
    if (stage === 'goals') setStage('controls');
    else pushNextRoute(ROUTE);
  };

  return (
    <OnboardingShell
      route={ROUTE}
      onBack={stage === 'controls' ? () => setStage('goals') : undefined}
      footer={<CapsuleButton label={en.onboarding.continue} onPress={handleContinue} disabled={!canContinue} />}
    >
      {stage === 'goals' ? (
        <FocusStage title={copy.title} options={GOAL_OPTIONS} selected={goals} onPress={(goal) => setGoals(toggle(goals, goal))} />
      ) : (
        <FocusStage
          title={copy.controlTitle}
          intro={copy.controlIntro}
          options={CONTROL_OPTIONS}
          selected={controls}
          onPress={(control) => setControls(toggle(controls, control))}
          note={copy.controlNote}
        />
      )}
    </OnboardingShell>
  );
}
