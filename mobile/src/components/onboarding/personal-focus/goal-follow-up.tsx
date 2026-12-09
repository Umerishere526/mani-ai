// ABOUTME: The personal focus screen's second step for the goal the person chose: the goal as a heading, a box to say
// ABOUTME: what is going on, and three ways mani could help, shaded darker to lighter like the goals above them.

import { StyleSheet, View } from 'react-native';
import { BodyText, Heading } from '@/components/onboarding';
import { SelectionOption } from '@/components/onboarding/selection/selection-option';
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
}

/** The longest note the person can write here; it stays on the device. */
const NOTE_MAX_LENGTH = 500;
const HAIRLINE = { borderWidth: StyleSheet.hairlineWidth } as const;

export function GoalFollowUp({ goal, note, onChangeNote, choice, onChoose }: GoalFollowUpProps) {
  const copy = en.onboarding.personalFocus.followUps[goal];

  return (
    <View className="gap-6">
      <View className="gap-2">
        <Heading bold>{copy.title}</Heading>
        <BodyText>{copy.intro}</BodyText>
      </View>
      <View className="rounded-2xl border-sage/40 bg-tonal/60 px-4 pt-3 pb-4" style={HAIRLINE}>
        <Text className="font-body text-[13px] text-muted">{copy.prompt}</Text>
        <TextInput
          className="mt-2 min-h-[44px] font-body text-[15px] text-pearl"
          value={note}
          onChangeText={onChangeNote}
          multiline
          maxLength={NOTE_MAX_LENGTH}
          accessibilityLabel={copy.prompt}
        />
      </View>
      <View className="gap-3">
        <BodyText>{en.onboarding.personalFocus.helpfulTitle}</BodyText>
        {copy.options.map((label, index) => (
          <SelectionOption
            key={label}
            label={label}
            align="start"
            selected={choice === index}
            shade={ladderShade(index, copy.options.length)}
            onPress={() => onChoose(index)}
            className="min-h-[52px] rounded-full px-6"
          />
        ))}
      </View>
    </View>
  );
}
