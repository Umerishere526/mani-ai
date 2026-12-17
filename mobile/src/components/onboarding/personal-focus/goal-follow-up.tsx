// ABOUTME: The personal focus screen's second step for the goal the person chose, laid out over the whole screen: the
// ABOUTME: goal as a heading, a box to say what is going on, three ways mani could help shaded darker to lighter, the action.

import { useState, type ReactNode } from 'react';
import { View } from 'react-native';
import { BodyText, CapsuleButton, Heading, HeadingLine } from '@/components/onboarding';
import { Text, TextInput } from '@/components/shared';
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
/** The question over the three ways to help starts where their labels do, past each capsule's padding and outline, and
 * sits a little above them without moving them (Manasa, 2026-12-16). */
const HELPFUL_TITLE = { paddingLeft: 25, transform: [{ translateY: -6 }] } as const;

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
      <HeadingLine />
      <View className="gap-2">
        <Heading bold>
          {copy.title}
        </Heading>
        <BodyText>{copy.intro}</BodyText>
      </View>
      <View className="h-8" />
      <View className="rounded-2xl border border-outline bg-tonal/60 px-4 pt-3 pb-4">
        <Text className="font-body text-[14px] text-muted">{copy.prompt}</Text>
        <TextInput
          className="mt-2 min-h-[88px] font-body text-[16px] text-pearl"
          value={note}
          onChangeText={onChangeNote}
          multiline
          rows={4}
          returnKeyType="done"
          submitBehavior="blurAndSubmit"
          maxLength={NOTE_MAX_LENGTH}
          accessibilityLabel={copy.prompt}
        />
      </View>
      <View className="min-h-5 flex-1" />
      <View className="gap-3">
        <BodyText className="mb-1 text-pearl" style={HELPFUL_TITLE}>
          {en.onboarding.personalFocus.helpfulTitle}
        </BodyText>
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
