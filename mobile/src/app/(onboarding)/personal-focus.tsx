// ABOUTME: Onboarding's "Your Personal Focus", three steps on one route: the one thing the person wants to achieve, a
// ABOUTME: closer look at that goal, then what is within their control; the back chevron steps back a step at a time.
// The answers stay on the screen; the profile has no field for them yet.

import { useState } from 'react';
import { CapsuleButton, OnboardingShell } from '@/components/onboarding';
import { CONTROL_OPTIONS, FocusStage, GOAL_OPTIONS, GoalFollowUp, type Control, type Goal } from '@/components/onboarding/personal-focus';
import en from '@/dictionaries/en.json';
import { pushNextRoute } from '@/lib/onboarding/navigation';
import { toggle } from '@/lib/onboarding/selection';

const ROUTE = '/(onboarding)/personal-focus';

type Stage = 'goal' | 'followUp' | 'controls';

/** The goal tiles are square and the control tiles a little wider than tall, as the lookbook draws them. */
const GOAL_TILE_ASPECT = 1;
const CONTROL_TILE_ASPECT = 0.75;

const PREVIOUS: Record<Stage, Stage | null> = { goal: null, followUp: 'goal', controls: 'followUp' };

export default function PersonalFocusScreen() {
  const [stage, setStage] = useState<Stage>('goal');
  const [goal, setGoal] = useState<Goal | null>(null);
  const [note, setNote] = useState('');
  const [help, setHelp] = useState<number | null>(null);
  const [controls, setControls] = useState<Control[]>([]);
  const copy = en.onboarding.personalFocus;

  const canContinue = stage === 'goal' ? goal !== null : stage === 'followUp' ? help !== null : controls.length > 0;
  const previous = PREVIOUS[stage];

  const chooseGoal = (next: Goal) => {
    if (next !== goal) setHelp(null);
    setGoal(next);
  };

  const handleContinue = () => {
    if (!canContinue) return;
    if (stage === 'goal') setStage('followUp');
    else if (stage === 'followUp') setStage('controls');
    else pushNextRoute(ROUTE);
  };

  const action = <CapsuleButton label={en.onboarding.continue} onPress={handleContinue} disabled={!canContinue} />;

  return (
    // The follow-up scrolls rather than fits, so its text box can take the keyboard and a tap outside the box closes it.
    <OnboardingShell
      fit={stage !== 'followUp'}
      route={ROUTE}
      onBack={previous ? () => setStage(previous) : undefined}
    >
      {stage === 'goal' || goal === null ? (
        <FocusStage title={copy.title} options={GOAL_OPTIONS} selected={goal ? [goal] : []} onPress={chooseGoal} tileAspect={GOAL_TILE_ASPECT} action={action} raised />
      ) : stage === 'followUp' ? (
        <GoalFollowUp goal={goal} note={note} onChangeNote={setNote} choice={help} onChoose={setHelp} action={action} />
      ) : (
        <FocusStage
          title={copy.controlTitle}
          intro={copy.controlIntro}
          options={CONTROL_OPTIONS}
          selected={controls}
          onPress={(control) => setControls(toggle(controls, control))}
          note={copy.controlNote}
          tileAspect={CONTROL_TILE_ASPECT}
          action={action}
        />
      )}
    </OnboardingShell>
  );
}
