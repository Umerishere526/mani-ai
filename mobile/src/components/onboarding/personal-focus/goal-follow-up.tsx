// ABOUTME: The personal focus screen's second step for the goal the person chose, laid out over the whole screen: the
// ABOUTME: goal as a heading, a box to say what is going on, three ways mani could help shaded darker to lighter, the action.

import { useState, type ReactNode } from 'react';
import { View } from 'react-native';
import { BodyText, CapsuleButton, Heading } from '@/components/onboarding';
import { KeyboardDoneBar, Text, TextInput } from '@/components/shared';
import en from '@/dictionaries/en.json';
import { ladderShade } from '@/lib/onboarding/grid';
import type { Goal } from './options';

export interface GoalFollowUpProps {
  goal: Goal;
  note: string;
  onChangeNote: (note: string) => void;
  /** Which of the three ways to help is chosen, by position. */
  choice: number | null;
  onChoose: (choice: number) => void;
  /** The step's Continue, placed right after the three ways to help as the mockups place it. */
  action: ReactNode;
}

/** The longest note the person can write here; it stays on the device. */
const NOTE_MAX_LENGTH = 500;
const NOTE_KEYBOARD_BAR = 'goal-follow-up-note';

export function GoalFollowUp({ goal, note, onChangeNote, choice, onChoose, action }: GoalFollowUpProps) {
  const copy = en.onboarding.personalFocus.followUps[goal];
  // The composition keeps the height it has with the keyboard closed: while the person types, the keyboard covers the
  // bottom of the screen and the space above it scrolls, instead of every gap collapsing and Continue jumping up.
  const [fullHeight, setFullHeight] = useState(0);

  return (
    <View
      className="flex-1"
      style={{ minHeight: fullHeight }}
      onLayout={(event) => setFullHeight(Math.max(fullHeight, event.nativeEvent.layout.height))}
    >
      <View className="gap-2">
        <Heading bold>
          {copy.title}
        </Heading>
        <BodyText>{copy.intro}</BodyText>
      </View>
      <View className="min-h-4 flex-1" />
      <View className="rounded-2xl border-hairline border-outline bg-tonal/60 px-4 pt-3 pb-4">
        <Text className="font-body text-[14px] text-muted">{copy.prompt}</Text>
        <TextInput
          className="mt-2 min-h-[40px] font-body text-[16px] text-pearl"
          value={note}
          onChangeText={onChangeNote}
          multiline
          rows={2}
          returnKeyType="done"
          submitBehavior="blurAndSubmit"
          inputAccessoryViewID={NOTE_KEYBOARD_BAR}
          maxLength={NOTE_MAX_LENGTH}
          accessibilityLabel={copy.prompt}
        />
        <KeyboardDoneBar nativeID={NOTE_KEYBOARD_BAR} />
      </View>
      <View className="min-h-5 flex-1" />
      <View className="gap-3">
        <BodyText className="mb-1 text-pearl">{en.onboarding.personalFocus.helpfulTitle}</BodyText>
        {copy.options.map((label, index) => (
          <CapsuleButton
            key={label}
            label={label}
            selected={choice === index}
            shade={ladderShade(index, copy.options.length)}
            onPress={() => onChoose(index)}
            className="items-start"
          />
        ))}
      </View>
      <View className="min-h-6 flex-1" />
      {action}
    </View>
  );
}
